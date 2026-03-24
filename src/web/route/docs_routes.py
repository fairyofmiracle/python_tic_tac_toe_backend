"""Swagger UI routes."""

import os
from flask import Blueprint, current_app, send_from_directory, Response

docs_bp = Blueprint("docs", __name__)


@docs_bp.route("/docs", methods=["GET"])
def swagger_ui():
    """Serve Swagger UI page."""
    html = """
<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <title>Tic-Tac-Toe API Docs</title>
    <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css" />
  </head>
  <body>
    <div id="swagger-ui"></div>
    <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
    <script>
      window.onload = () => {
        window.ui = SwaggerUIBundle({
          url: "/docs/openapi.yaml",
          dom_id: "#swagger-ui"
        });
      };
    </script>
  </body>
</html>
"""
    return Response(html, mimetype="text/html")


@docs_bp.route("/docs/openapi.yaml", methods=["GET"])
def openapi_spec():
    """Serve OpenAPI specification file."""
    docs_dir = os.path.join(current_app.root_path, "docs")
    return send_from_directory(docs_dir, "openapi.yaml", mimetype="application/yaml")
