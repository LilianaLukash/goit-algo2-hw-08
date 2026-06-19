import random
import sys
import time
from collections import OrderedDict

if hasattr(sys.stdout, "reconfigure"):
  sys.stdout.reconfigure(encoding="utf-8")


class LRUCache:
  def __init__(self, capacity: int):
    self.capacity = capacity
    self.cache = OrderedDict()

  def get(self, key):
    if key not in self.cache:
      return -1
    self.cache.move_to_end(key)
    return self.cache[key]

  def put(self, key, value):
    if key in self.cache:
      self.cache.move_to_end(key)
    self.cache[key] = value
    if len(self.cache) > self.capacity:
      self.cache.popitem(last=False)


range_cache = LRUCache(1000)


def range_sum_no_cache(array, left, right):
  return sum(array[left : right + 1])


def update_no_cache(array, index, value):
  array[index] = value


def range_sum_with_cache(array, left, right):
  key = (left, right)
  result = range_cache.get(key)
  if result == -1:
    result = sum(array[left : right + 1])
    range_cache.put(key, result)
  return result


def update_with_cache(array, index, value):
  array[index] = value
  for key in list(range_cache.cache.keys()):
    left, right = key
    if left <= index <= right:
      del range_cache.cache[key]


def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
  hot = [
    (random.randint(0, n // 2), random.randint(n // 2, n - 1))
    for _ in range(hot_pool)
  ]
  queries = []
  for _ in range(q):
    if random.random() < p_update:
      idx = random.randint(0, n - 1)
      val = random.randint(1, 100)
      queries.append(("Update", idx, val))
    else:
      if random.random() < p_hot:
        left, right = random.choice(hot)
      else:
        left = random.randint(0, n - 1)
        right = random.randint(left, n - 1)
      queries.append(("Range", left, right))
  return queries


def run_queries(array, queries, use_cache):
  for query in queries:
    if query[0] == "Range":
      _, left, right = query
      if use_cache:
        range_sum_with_cache(array, left, right)
      else:
        range_sum_no_cache(array, left, right)
    else:
      _, index, value = query
      if use_cache:
        update_with_cache(array, index, value)
      else:
        update_no_cache(array, index, value)


def main():
  n = 100_000
  q = 50_000

  random.seed(42)
  base_array = [random.randint(1, 100) for _ in range(n)]
  queries = make_queries(n, q)

  array_no_cache = base_array.copy()
  start = time.perf_counter()
  run_queries(array_no_cache, queries, use_cache=False)
  time_no_cache = time.perf_counter() - start

  range_cache.cache.clear()
  array_with_cache = base_array.copy()
  start = time.perf_counter()
  run_queries(array_with_cache, queries, use_cache=True)
  time_with_cache = time.perf_counter() - start

  speedup = time_no_cache / time_with_cache if time_with_cache > 0 else 0

  print(f"Без кешу : {time_no_cache:6.2f} c")
  print(f"LRU-кеш  : {time_with_cache:6.2f} c  (прискорення ×{speedup:.1f})")


if __name__ == "__main__":
  main()
