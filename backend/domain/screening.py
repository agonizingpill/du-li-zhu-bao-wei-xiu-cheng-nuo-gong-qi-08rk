from math import sqrt

# 同类工序至少需要多少条班长放行样本，才允许自动给出正常工时范围。
MIN_SAMPLES = 3
APPROVED = '已核准'
PENDING = '待复核'
RETURNED = '已退回'
REVIEW_STATES = (APPROVED, PENDING, RETURNED)


def reference_range(samples):
    """用同类已放行工时（已排除本件）估计正常范围：均值 ± 2 个样本标准差。"""
    n = len(samples)
    stats = {'sample_count': n, 'min_samples': MIN_SAMPLES}
    if n < MIN_SAMPLES:
        stats['reason'] = f'同类核准样本不足（{n}/{MIN_SAMPLES}），请班长复核'
        return stats
    mean = sum(samples) / n
    sd = sqrt(sum((value - mean) ** 2 for value in samples) / (n - 1))
    stats.update(mean=round(mean, 2), sd=round(sd, 2),
                 lower=round(mean - 2 * sd, 2), upper=round(mean + 2 * sd, 2))
    return stats


def verdict_for(stats, minutes):
    """样本不足或超出范围都进入班长复核；范围内由预筛自动放行。"""
    if 'lower' not in stats:
        return PENDING, stats['reason']
    if stats['lower'] <= minutes <= stats['upper']:
        return APPROVED, f"落入同类正常工时范围 {stats['lower']}–{stats['upper']} 分钟"
    return PENDING, f"工台分钟超出同类正常范围 {stats['lower']}–{stats['upper']}，请班长复核"
