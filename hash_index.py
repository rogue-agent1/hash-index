#!/usr/bin/env python3
"""Hash index — extendible hashing for database indexes."""
import hashlib, sys

class HashIndex:
    def __init__(self, bucket_size=4):
        self.bucket_size = bucket_size
        self.global_depth = 1
        self.directory = [[] for _ in range(2)]
        self.stats = {"lookups": 0, "splits": 0, "inserts": 0}
    def _hash(self, key):
        return int(hashlib.sha256(str(key).encode()).hexdigest(), 16)
    def _bucket_id(self, key):
        return self._hash(key) & ((1 << self.global_depth) - 1)
    def insert(self, key, value):
        self.stats["inserts"] += 1
        bid = self._bucket_id(key)
        bucket = self.directory[bid]
        for i, (k, v) in enumerate(bucket):
            if k == key: bucket[i] = (key, value); return
        if len(bucket) < self.bucket_size:
            bucket.append((key, value))
        else:
            self._split(bid)
            self.insert(key, value)
    def _split(self, bid):
        self.stats["splits"] += 1
        if self.global_depth >= 20: return
        self.global_depth += 1
        old = self.directory
        self.directory = [[] for _ in range(1 << self.global_depth)]
        for b in old:
            for k, v in b:
                new_bid = self._bucket_id(k)
                self.directory[new_bid].append((k, v))
    def get(self, key):
        self.stats["lookups"] += 1
        bid = self._bucket_id(key)
        for k, v in self.directory[bid]:
            if k == key: return v
        return None
    def delete(self, key):
        bid = self._bucket_id(key)
        self.directory[bid] = [(k,v) for k,v in self.directory[bid] if k != key]

if __name__ == "__main__":
    idx = HashIndex(bucket_size=4)
    for i in range(100): idx.insert(f"key-{i}", f"val-{i}")
    for i in [0, 50, 99, 200]:
        print(f"  get(key-{i}) = {idx.get(f'key-{i}')}")
    print(f"\nDepth: {idx.global_depth}, Buckets: {len(idx.directory)}")
    print(f"Stats: {idx.stats}")
