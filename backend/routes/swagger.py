# backend/routes/swagger.py
"""Swagger UI endpoint for the HRM API.
Uses flasgger to automatically generate OpenAPI docs from route docstrings.
The UI is available at `/api/docs`.
"""
from flask import Blueprint, jsonify, request
from flasgger import Swagger

bp = Blueprint('swagger', __name__, url_prefix='/api')

def init_swagger(app):
    """Initialize Flasgger Swagger UI on the Flask app.
    The Swagger UI will read the docstrings of the registered routes.
    """
    swagger = Swagger(app, template={
        "info": {
            "title": "HRM Dashboard API",
            "description": "International HRM Dashboard API adhering to the private research entity standard.",
            "version": "1.0.0"
        },
        "basePath": "/",
        "schemes": ["http"]
    })
    return swagger

@bp.route('/docs')
def docs():
    """Redirect to the Swagger UI page.
    Flasgger registers the UI at `/apidocs` by default.
    """
    return jsonify({"message": "Swagger UI is available at /apidocs"})
