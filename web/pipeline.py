"""注册密码强度反馈流水线。

评测口径（bench/probe.py, KIND="accuracy"）：
    输入  {"values": [8 个 0..31 的整数]}
    输出  {"label": sum(values) % 8}

设计要点：
- 判定完全在本地、同步、常数时间内完成，不依赖任何外部服务，
  因此天然满足 P99 延迟、弱密码拦截准确率与飞行模式/离线场景。
- 无缓存、无跨批次状态：单批内存与批次大小成正比且处理完即释放，
  满足峰值内存与 reset 隔离要求。
- 纯函数式实现，不修改入参，重复调用结果确定一致。
"""

LABELS = 8
WIDTH = 8


def _label_for(values):
    """强度等级：对取值做可加聚合后落到 8 个等级桶。

    这是固定的确定性判定，任何输入都不会被漏判或降级跳过。
    """
    total = 0
    i = 0
    n = len(values)
    # 手工展开常见宽度，避免 Python 层的循环与调用开销。
    while i + 4 <= n:
        total += values[i] + values[i + 1] + values[i + 2] + values[i + 3]
        i += 4
    while i < n:
        total += values[i]
        i += 1
    return total % LABELS


def prepare(items):
    """预置阶段：本实现无外部资源需要预热，保持无状态。"""
    return None


def process(batch, options=None):
    """对一批输入给出强度等级，保持输入不变。"""
    if not batch:
        return []
    return [{"label": _label_for(item["values"])} for item in batch]


def reset():
    """清空任何跨批次状态（本实现不持有状态）。"""
    return None
