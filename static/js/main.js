// Smart Recognition System - Main JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Auto-dismiss alerts after 5 seconds
    setTimeout(function() {
        document.querySelectorAll('.alert-dismissible').forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // Initialize tooltips
    var tooltips = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltips.forEach(function(el) {
        new bootstrap.Tooltip(el);
    });

    // Initialize popovers
    var popovers = document.querySelectorAll('[data-bs-toggle="popover"]');
    popovers.forEach(function(el) {
        new bootstrap.Popover(el);
    });
});

// WebSocket connection manager
class WSManager {
    constructor() {
        this.connections = {};
        this.reconnectDelay = 3000;
    }

    connect(name, url, handlers) {
        if (this.connections[name]) {
            return this.connections[name];
        }

        var ws = new WebSocket(url);
        this.connections[name] = ws;

        ws.onopen = function() {
            console.log('WS connected:', name);
            if (handlers && handlers.onopen) handlers.onopen();
        };

        ws.onmessage = function(event) {
            try {
                var data = JSON.parse(event.data);
                if (handlers && handlers.onmessage) {
                    handlers.onmessage(data);
                }
            } catch (e) {
                console.error('WS parse error:', e);
            }
        };

        ws.onclose = function() {
            console.log('WS disconnected:', name);
            if (handlers && handlers.onclose) handlers.onclose();
            // Reconnect
            var self = this;
            setTimeout(function() {
                delete self.connections[name];
                self.connect(name, url, handlers);
            }, this.reconnectDelay);
        }.bind(this);

        ws.onerror = function(e) {
            console.error('WS error:', name, e);
        };

        return ws;
    }

    disconnect(name) {
        if (this.connections[name]) {
            this.connections[name].close();
            delete this.connections[name];
        }
    }

    send(name, data) {
        if (this.connections[name] && this.connections[name].readyState === WebSocket.OPEN) {
            this.connections[name].send(JSON.stringify(data));
        }
    }
}

var wsManager = new WSManager();

// WebSocket location helper
function wsUrl(path) {
    var protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    var host = window.location.host;
    return protocol + '//' + host + path;
}
