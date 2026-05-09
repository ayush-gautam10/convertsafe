#!/usr/bin/env python3
"""
Cloud Run wrapper for ConvertSafe Flask application
"""

import os
import sys

# Add project directory to path
sys.path.insert(0, os.path.dirname(__file__))

from convertsafe_production import app

if __name__ == "__main__":
    # Get port from environment (Cloud Run uses PORT env var)
    port = int(os.environ.get("PORT", 8080))
    
    # Run with gunicorn or Flask dev server
    # Cloud Run will use gunicorn from requirements.txt
    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
