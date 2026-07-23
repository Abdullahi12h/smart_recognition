import logging
import pickle
import cv2
import numpy as np
from pathlib import Path
from django.conf import settings
from django.core.files import File
from django.core.files.uploadedfile import UploadedFile, InMemoryUploadedFile, TemporaryUploadedFile

logger = logging.getLogger("recognition")


class FaceEngine:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.model_name = settings.FACE_RECOGNITION["MODEL_NAME"]
        self.detection_threshold = settings.FACE_RECOGNITION["DETECTION_THRESHOLD"]
        self.recognition_threshold = settings.FACE_RECOGNITION["RECOGNITION_THRESHOLD"]
        self._load_model()

    def _load_model(self):
        try:
            import insightface
            from insightface.app import FaceAnalysis
            self._model = FaceAnalysis(name=self.model_name, root=str(Path.home() / ".insightface"))
            self._model.prepare(ctx_id=settings.FACE_RECOGNITION.get("DEVICE_ID", -1), det_thresh=self.detection_threshold)
            logger.info(f"Face model {self.model_name} loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load InsightFace model: {e}")
            self._model = None

    @property
    def model(self):
        if self._model is None:
            self._load_model()
        return self._model

    def _image_to_array(self, image_input):
        if isinstance(image_input, np.ndarray):
            return image_input
        if isinstance(image_input, (UploadedFile, InMemoryUploadedFile, TemporaryUploadedFile)):
            file_bytes = np.frombuffer(image_input.read(), np.uint8)
            return cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        if isinstance(image_input, (str, Path)):
            return cv2.imread(str(image_input))
        if isinstance(image_input, File):
            file_bytes = np.frombuffer(image_input.read(), np.uint8)
            return cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        try:
            file_bytes = np.frombuffer(image_input.read(), np.uint8)
            return cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        except Exception:
            pass
        raise TypeError(f"Cannot convert {type(image_input)} to numpy array")

    def extract_faces(self, image):
        if self.model is None:
            logger.error("Face model not available")
            return []
        try:
            img_array = self._image_to_array(image)
            if img_array is None:
                logger.error("Failed to decode image")
                return []
            faces = self.model.get(img_array)
            return faces
        except Exception as e:
            logger.error(f"Face extraction error: {e}")
            return []

    def generate_embedding(self, image):
        faces = self.extract_faces(image)
        if not faces:
            return None
        return faces[0].embedding

    def get_embeddings(self, image):
        faces = self.extract_faces(image)
        if not faces:
            return []
        return [
            {
                "embedding": face.embedding,
                "bbox": face.bbox.tolist() if hasattr(face.bbox, "tolist") else face.bbox,
                "landmarks": face.landmarks.tolist() if hasattr(face.landmarks, "tolist") and face.landmarks is not None else None,
                "det_score": float(face.det_score),
            }
            for face in faces
        ]

    def compare_embeddings(self, emb1, emb2):
        if emb1 is None or emb2 is None:
            return 0.0
        try:
            emb1 = np.array(emb1)
            emb2 = np.array(emb2)
            emb1 = emb1 / np.linalg.norm(emb1)
            emb2 = emb2 / np.linalg.norm(emb2)
            similarity = float(np.dot(emb1, emb2))
            return max(0.0, min(1.0, similarity))
        except Exception as e:
            logger.error(f"Comparison error: {e}")
            return 0.0

    def recognize_face(self, embedding, threshold=None):
        if threshold is None:
            threshold = self.recognition_threshold

        from students.models import FaceEmbedding, Student
        all_embeddings = FaceEmbedding.objects.select_related("student").all()

        best_match = None
        best_score = 0.0

        for fb in all_embeddings:
            try:
                stored_emb = pickle.loads(fb.embedding)
                score = self.compare_embeddings(embedding, stored_emb)
                if score > best_score:
                    best_score = score
                    best_match = fb.student
            except Exception as e:
                logger.warning(f"Error comparing embedding {fb.id}: {e}")
                continue

        if best_score >= threshold:
            return best_match, best_score
        return None, best_score

    def recognize_faces_in_image(self, image):
        faces = self.get_embeddings(image)
        results = []

        for face_data in faces:
            embedding = face_data["embedding"]
            student, confidence = self.recognize_face(embedding)
            results.append({
                "student": student,
                "confidence": confidence,
                "bbox": face_data["bbox"],
                "landmarks": face_data["landmarks"],
                "is_known": student is not None,
            })

        return results
