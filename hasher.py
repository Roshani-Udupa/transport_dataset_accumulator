import hashlib

def calculate_hash(image_data):
    """
    Calculates the MD5 hash of the binary image data.
    """
    return hashlib.md5(image_data).hexdigest()

class DuplicateFilter:
    def __init__(self):
        self.seen_hashes = set()

    def is_duplicate(self, image_data):
        """
        Returns True if the image data has been seen before.
        Adds the hash to the set if it's new.
        """
        img_hash = calculate_hash(image_data)
        if img_hash in self.seen_hashes:
            return True
        self.seen_hashes.add(img_hash)
        return False
