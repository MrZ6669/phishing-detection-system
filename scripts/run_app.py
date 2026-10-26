"""
Run the PhishShield AI FastAPI Application.
Accessible at http://127.0.0.1:8001/
"""
import sys
from pathlib import Path

# Add project root to sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import uvicorn

if __name__ == "__main__":
    print(f"Starting PhishShield AI server from {root_dir}...")
    print("Web Console: http://127.0.0.1:8001/")
    print("API Documentation: http://127.0.0.1:8001/docs")
    uvicorn.run(
        "ml_service.app.main:app",
        host="127.0.0.1",
        port=8001,
        log_level="info"
    )
