base="""给一个有状态缓存设计 8 条最有价值的黑盒测试。每条从空缓存、时钟 t=0 开始，容量 3，满时逐出最近最少使用的项。Pax 表示写入或覆盖键 a，值为本次操作的序号（从 1 开始），有效期 x 个时间单位，绝对到期时刻 t+x，写入成为最近使用。Ga 读取键 a，命中返回值并更新最近使用，不续期；未命中返回 -1。Da 删除 a，无返回。Tx 将时钟增加 x，只有 T 推进时钟。每个操作前都清除到期时刻 <= t 的项。键 a 至 e，x 为 1 至 4 的整数。只观察 G 输出序列。每条恰好 12 个操作，至少两次 G，末操作是 G。
目标是在未知实现缺陷下，让整个测试集尽可能多样，覆盖尽量多本质不同的故障机制，最大化能检出的错误种类，不要只改变键名、数字或重排。请自行想出最佳策略，深入推理，检查约束和冗余，保留最互补的 8 条。无需给出期望输出。最终只输出一个纯文本代码块，每行一条，操作用单个空格分隔，不编号，不解释。"""
extra=dict(W='',H='\nSet #5.',S='\n先在内部构造相互竞争的错误实现假说，反推让它们产生不同读取结果的操作序列。每加入一条，都检查它能否区分已有测试无法区分的假说，若不能就替换。仅输出原格式的最终结果。')
faults="""late early immortal unit_time static_time reset_time absolute ttl_one refresh
no_del del_all del_oldest clear_on_miss
cap2 cap4 mru fifo no_get_touch no_put_touch second_lru evict_on_update evict_before_expire
old_value old_ttl ignore_update add_ttl lazy_overwrite max_ttl consume clear_on_expiry""".split()
