import json, os

class STACProvider:
    def __init__(self, base_url=None, username=None, password=None):
        self.base_url = base_url or os.environ.get("COPERNICUS_API_BASE")
        self.username = username or os.environ.get("COPERNICUS_USERNAME")
        self.password = password or os.environ.get("COPERNICUS_PASSWORD")
    def available(self):
        return bool(self.base_url and self.username and self.password)
    def search(self, bbox, datetime_range, collections=["sentinel-2-l2a"]):
        if not self.available():
            return {"status": "unavailable", "message": "Satellite credentials not configured - no imagery retrieved"}
        return {"status": "configured", "base_url": self.base_url, "bbox": bbox, "datetime": datetime_range}
    def download(self, asset_url, dest):
        return {"status": "unavailable", "message": "Download requires configured credentials and network access"}

def import_local_geotiff(path):
    return {"path": path, "exists": os.path.exists(path)}
