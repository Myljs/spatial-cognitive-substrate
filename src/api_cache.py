#!/usr/bin/env python3
"""
api_cache.py — API响应缓存层 v1.0
压缩策略：对相同/相似的API请求直接从缓存返回，避免重复计算

用法：
    from api_cache import APICache
    cache = APICache()

    # 写入缓存
    cache.put("service_name", prompt_text, response_data, metadata)

    # 读取缓存（精确匹配）
    result = cache.get("service_name", prompt_text)

    # 统计
    stats = cache.stats()
"""

import json, os, hashlib, time
from collections import defaultdict
from typing import Optional

CACHE_FILE = os.path.expanduser("./experience/api_cache.jsonl")

class APICache:
    """API响应缓存：写透(read-through write-through) + 精确匹配"""

    def __init__(self, filepath: str = CACHE_FILE):
        self.filepath = filepath
        self._memory: dict[str, dict] = {}  # key_hash → entry
        self._hits = 0
        self._misses = 0
        self._load()

    def _load(self):
        if not os.path.exists(self.filepath):
            return
        try:
            with open(self.filepath, 'r') as f:
                for line in f:
                    if not line.strip():
                        continue
                    entry = json.loads(line)
                    self._memory[entry['key']] = entry
        except (json.JSONDecodeError, FileNotFoundError):
            pass

    def _save(self, entry: dict):
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        with open(self.filepath, 'a') as f:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')

    def _make_key(self, service: str, prompt: str) -> str:
        """生成缓存key: sha256(service + prompt)"""
        raw = f"{service}:::{prompt}"
        return hashlib.sha256(raw.encode()).hexdigest()

    def get(self, service: str, prompt: str, max_age_hours: float = 24) -> Optional[dict]:
        """读取缓存。max_age_hours=过期时间"""
        key = self._make_key(service, prompt)
        entry = self._memory.get(key)
        if not entry:
            self._misses += 1
            return None
        # 检查过期
        age = time.time() - entry.get('timestamp', 0)
        if age > max_age_hours * 3600:
            self._misses += 1
            return None
        self._hits += 1
        return entry.get('response')

    def put(self, service: str, prompt: str, response: dict, metadata: dict = None):
        """写入缓存"""
        key = self._make_key(service, prompt)
        entry = {
            'key': key,
            'service': service,
            'timestamp': time.time(),
            'response': response,
            'prompt_length': len(prompt),
            'metadata': metadata or {},
        }
        self._memory[key] = entry
        self._save(entry)

    def stats(self) -> dict:
        """缓存统计"""
        total = self._hits + self._misses
        hit_rate = self._hits / total if total else 0
        return {
            'entries': len(self._memory),
            'hits': self._hits,
            'misses': self._misses,
            'hit_rate': round(hit_rate, 4),
            'file_size': os.path.getsize(self.filepath) if os.path.exists(self.filepath) else 0,
        }

    def clear(self):
        """清空缓存"""
        self._memory.clear()
        self._hits = 0
        self._misses = 0
        if os.path.exists(self.filepath):
            os.remove(self.filepath)


if __name__ == '__main__':
    # 自测
    cache = APICache('/tmp/test_cache.jsonl')
    cache.clear()

    # 写入
    cache.put('codex', '生成fibonacci函数', {'result': 'ok'})
    cache.put('codex', '生成sort函数', {'result': 'ok'})

    # 命中
    r = cache.get('codex', '生成fibonacci函数')
    assert r == {'result': 'ok'}
    print(f'✅ 缓存命中: {r}')

    # 未命中
    r = cache.get('codex', '生成不存在的函数')
    assert r is None
    print(f'✅ 缓存未命中: None')

    # 统计
    s = cache.stats()
    assert s['entries'] == 2
    assert s['hit_rate'] == 0.5
    print(f'✅ 统计: entries={s["entries"]} hit_rate={s["hit_rate"]}')

    cache.clear()
    print('全部测试通过 ✅')
