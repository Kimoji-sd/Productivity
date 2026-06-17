export interface PageDescription {
  purpose: string
  usage: string
}

export const pageDescriptions = {
  dashboard: {
    purpose: '一眼掌握当前方向、本周交付、风险预警与习惯/专注趋势，作为每日工作的起点。',
    usage: '每天打开先看焦点卡片与必交付任务；关注风险预警及时处理；通过快捷入口跳转到待处理模块。也可让 AI 管家帮你解读数据并调整计划。',
  },
  inbox: {
    purpose: '快速捕获尚未分类的想法、承诺与待办，避免遗漏或打断当前专注。',
    usage: '有念头时先记入收件箱，不立即处理。定期清空：是目标则移至目标，需协调则建项目，可执行则建任务，暂不承诺则放暂存想法。左侧列表点选编辑，或告诉 AI「帮我分流收件箱」。',
  },
  goals: {
    active: {
      purpose: '定义你真正想达成的结果型目标，为项目和任务提供方向锚点。',
      usage: '每个活跃目标写清「为什么重要」与当前里程碑。点击「新建」或选中列表项在右侧编辑；关联项目与任务后可在仪表盘看到进度。暂缓的目标请移至「暂缓目标」。',
    },
    someday: {
      purpose: '存放尚未承诺、但值得以后 revisit 的目标，避免与当前焦点混淆。',
      usage: '定期回顾（建议每月）：有资源与意愿时升级为活跃目标，否则继续搁置或删除。不要在此堆积过多条目。',
    },
    default: {
      purpose: '管理你的结果型目标，区分已承诺与暂缓方向。',
      usage: '左侧选择子分类筛选列表；右侧编辑详情。用 AI 可以说「帮我梳理当前目标优先级」。',
    },
  },
  projects: {
    active: {
      purpose: '跟踪需要多步协调的在途工作，确保每个项目都有明确的下一步行动。',
      usage: '为项目填写负责人、截止日期与 next action。超过 7 天未更新会在仪表盘预警。将具体步骤拆成任务并关联到本项目。',
    },
    waiting: {
      purpose: '记录被外部因素阻塞的项目，避免遗忘跟进。',
      usage: '写清「等待谁/什么」与跟进日期。到日后检查是否可移回进行中，或降级/关闭项目。',
    },
    default: {
      purpose: '用项目组织比单任务更复杂的工作单元。',
      usage: '左侧按状态筛选；右侧维护详情。阻塞时移至等待中并设跟进日。',
    },
  },
  tasks: {
    next_actions: {
      purpose: '存放随时可执行的具体下一步，是 GTD 式执行清单的核心。',
      usage: '任务要足够小、足够具体。设置优先级与能量需求，按状态执行。勾选 checkbox 可快速标记完成。must_ship 任务会出现在仪表盘。',
    },
    this_week: {
      purpose: '锁定本周承诺交付的任务，控制负载、防止过度承诺。',
      usage: '每周初从 next actions 中挑选本周必做项移入此列表。结合仪表盘燃尽图跟踪完成节奏。',
    },
    waiting: {
      purpose: '跟踪等待他人回复或外部输入的任务。',
      usage: '填写 waiting_on 说明阻塞原因。收到反馈后移回 next actions 或本周任务继续推进。',
    },
    done: {
      purpose: '归档已完成且有参考价值的任务，供回顾使用。',
      usage: '完成时自动或手动移入。周回顾时可浏览本周 done 列表总结收获。',
    },
    default: {
      purpose: '管理可执行的具体行动项，按情境分类推进。',
      usage: '切换顶部 Tab 或侧边栏子菜单；支持列表与看板视图。左侧点选、右侧编辑，或拖拽看板列（列表视图勾选完成）。',
    },
  },
  habits: {
    active: {
      purpose: '培养稳定的行为模式，用最小版本降低启动摩擦，积累连续打卡。',
      usage: '为每个习惯设定触发条件、最小可接受版本与意义。每日打卡更新连续天数；遇到困难在「摩擦记录」中记录并制定对策。',
    },
    friction: {
      purpose: '记录打破习惯一致性的具体障碍，用于迭代习惯设计而非自责。',
      usage: '当某习惯反复失败时，记录当时情境与对策。周回顾时查看模式，调整触发条件或缩小最小版本。',
    },
    default: {
      purpose: '系统化地建立与维护日常习惯。',
      usage: '左侧管理习惯列表；右侧编辑详情。Dashboard 有 30 天打卡热力图。',
    },
  },
  planning: {
    daily: {
      purpose: '在每天早上明确「今日必赢」与 Top 3，保护专注时间不被侵蚀。',
      usage: '每天一条计划记录。填写 must_win（今天完成就算赢）和 top3（JSON 数组如 ["写报告","运动","回邮件"]）。晨间启动 routine 时更新。',
    },
    weekly: {
      purpose: '在周一设定本周要达成的成果与受保护的时间块，对齐目标与项目。',
      usage: '每周初创建/更新本周计划：写 outcomes、protected_time、constraints。与周回顾配合使用，周末对照完成情况。',
    },
    focus: {
      purpose: '预先规划深度工作与恢复的时间窗口，减少临时决策消耗。',
      usage: '为每周计划配置专注块：目的、最佳时段、事后恢复方式。按 day_of_week 分配到具体日期。也可通过 AI 根据能量曲线生成。',
    },
    default: {
      purpose: '日计划与周计划结合，把时间块规划落地。',
      usage: '通过侧边栏切换每日/每周/专注块子页面。',
    },
  },
  reviews: {
    weekly: {
      purpose: '每周重置：庆祝收获、识别停滞、决定放弃项、设定下周焦点。',
      usage: '建议每周五或周日完成。填写 wins / stalled / to_drop / next_focus。完成后根据 next_focus 调整本周任务与项目优先级。',
    },
    monthly: {
      purpose: '月度反思：看见模式、调整系统，而非仅追任务。',
      usage: '每月初回顾上月：wins、patterns、changes_next。据此更新目标、习惯与个人设置（Memory）。',
    },
    default: {
      purpose: '周期性回顾，防止系统在忙碌中漂移。',
      usage: '选择周回顾或月回顾子页面，点击新建或编辑历史记录。',
    },
  },
  commitments: {
    promise: {
      purpose: '跟踪对他人的承诺，维护信任边界，避免过度承诺。',
      usage: '记录承诺内容、对象与截止日期。临近 deadline 会在仪表盘预警。完成后标记 fulfilled，无法完成则标记 broken 并复盘。',
    },
    delegated: {
      purpose: '跟踪已委托给他人的工作，确保不失控也不微管理。',
      usage: '记录委托事项、受托人与检查日期。到 check_in_date 主动跟进，无需每天盯进度。',
    },
    default: {
      purpose: '统一管理对外承诺与委托事项。',
      usage: '左侧筛选类型；右侧维护详情。与关机 routine 配合，每日检查即将到期的承诺。',
    },
  },
  focus: {
    sessions: {
      purpose: '记录深度工作会话，发现专注模式与有效时长。',
      usage: '每次专注后记录目标、计划/实际分钟与结果。Dashboard 汇总本周专注总时长。用于优化时间块规划。',
    },
    distractions: {
      purpose: '识别重复出现的干扰源，制定可执行的对抗策略。',
      usage: '被打断时快速记录 trigger 与 pattern，写下 countermeasure。周回顾时查看高频干扰并调整环境或边界。',
    },
    default: {
      purpose: '量化专注质量，系统性减少干扰。',
      usage: '在深度工作后记 session，遇干扰记 distraction。配合规划模块的专注块使用。',
    },
  },
  routines: {
    morning: {
      purpose: '定义早晨启动程序，减少起床后决策疲劳，快速进入工作状态。',
      usage: '按 step_order 排列步骤（如：喝水→回顾今日计划→处理收件箱 15 分钟）。保持简短可执行，约 3–5 步。',
    },
    shutdown: {
      purpose: '定义下班关机仪式，清空大脑、整理明日入口，防止工作侵入休息。',
      usage: '按顺序记录：收尾任务、更新明日计划、清空收件箱、写下牵挂事项。每天下班前走一遍。',
    },
    default: {
      purpose: '用固定程序衔接工作与非工作边界。',
      usage: '分别为早晨启动与关机程序添加步骤，is_active 控制是否启用。',
    },
  },
  someday: {
    purpose: '停放尚未承诺的想法与机会，既不丢失也不占用当前注意力。',
    usage: '快速记录 content 与 category（idea / opportunity / maybe_later）。月度回顾时决定：激活为项目/目标、继续搁置或删除。',
  },
  memory: {
    purpose: '保存个人工作风格、能量节律、约束与偏好，供你与 AI 管家做出更贴合的决策。',
    usage: '用 key-value 记录，如 energy_peak_start、work_style、constraints。AI 聊天时会读取这些设置。建议先填写能量高峰时段与主要约束。',
  },
} as const

type DescRecord = typeof pageDescriptions

export function pickDescription(
  section: keyof DescRecord,
  variant?: string | null
): PageDescription {
  const entry = pageDescriptions[section]
  if ('purpose' in entry && 'usage' in entry) return entry as PageDescription
  const variants = entry as Record<string, PageDescription>
  if (variant && variants[variant]) return variants[variant]
  if (variants.default) return variants.default
  const first = Object.values(variants)[0]
  return first
}
