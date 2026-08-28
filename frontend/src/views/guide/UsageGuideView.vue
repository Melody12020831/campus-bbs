<template>
  <section class="guide-view">
    <div class="guide-hero panel">
      <p class="panel-kicker">Campus BBS</p>
      <h1>使用文档</h1>
      <p class="guide-subtitle">了解校园论坛的各个功能，快速上手使用。</p>
    </div>

    <div class="guide-sections">
      <article class="guide-card panel" v-for="section in sections" :key="section.id">
        <div class="guide-card-header">
          <span class="guide-icon">{{ section.icon }}</span>
          <h2 class="guide-title">{{ section.title }}</h2>
        </div>
        <p class="guide-desc">{{ section.desc }}</p>
        <ul v-if="section.items" class="guide-list">
          <li v-for="item in section.items" :key="item">{{ item }}</li>
        </ul>
      </article>
    </div>
  </section>
</template>

<script setup>
/** Section definitions for the usage guide page. */
const sections = [
  {
    id: 'boards',
    icon: '📋',
    title: '浏览板块与帖子',
    desc: '首页展示所有板块列表，点击板块名称进入该板块，查看其中的帖子。',
    items: [
      '首页「板块列表」展示前 6 个活跃板块，点击「查看全部」进入完整板块页',
      '板块页按时间倒序展示帖子，支持无限滚动加载',
      '帖子卡片显示标题、作者、回复数和发布时间',
    ],
  },
  {
    id: 'create',
    icon: '✍️',
    title: '发布帖子',
    desc: '点击右上角「发帖」按钮，选择板块、填写标题和正文即可发布。',
    items: [
      '支持 Markdown 语法（标题、列表、代码块、引用等）',
      '支持上传图片附件（单张不超过 10MB）',
      '可选择匿名发帖，匿名 ID 在同帖内保持一致',
      '支持保存草稿，草稿仅自己可见',
      '发布后可编辑帖子内容；超过编辑时限后不可修改',
    ],
  },
  {
    id: 'interact',
    icon: '💬',
    title: '评论与互动',
    desc: '在帖子详情页可以查看和发表评论，支持对评论进行回复。',
    items: [
      '评论支持嵌套回复，形成对话树',
      '可以对帖子和评论点赞，再次点击取消点赞',
      '可以收藏感兴趣的帖子，在个人中心查看收藏列表',
      '可以关注其他用户，关注后可在个人中心查看关注列表',
    ],
  },
  {
    id: 'notifications',
    icon: '🔔',
    title: '通知系统',
    desc: '当有人点赞、评论、回复你的内容，或你的举报被处理时，你会收到通知。',
    items: [
      '顶部导航栏的通知图标显示未读数量',
      '点击通知图标展开下拉列表，快速查看最新通知',
      '点击通知可跳转到对应的帖子或评论',
      '支持标记单个已读和全部已读',
    ],
  },
  {
    id: 'search',
    icon: '🔍',
    title: '搜索功能',
    desc: '通过关键词搜索全站帖子标题和内容。',
    items: [
      '在首页顶部搜索框输入关键词，按回车搜索',
      '搜索结果按相关度排序，展示匹配的帖子列表',
      '支持对帖子标题和正文的全文搜索',
    ],
  },
  {
    id: 'reputation',
    icon: '⭐',
    title: '积分与排行榜',
    desc: '通过参与社区活动获取积分，积分影响用户等级。',
    items: [
      '发帖获得 10 分，评论获得 5 分，收到点赞获得 2 分',
      '积分排行榜按周榜、月榜、总榜展示',
      '可在个人中心查看自己的积分流水和等级',
    ],
  },
  {
    id: 'hot',
    icon: '🔥',
    title: '热帖推荐',
    desc: '首页右侧展示当前最受欢迎的帖子，帮助发现优质内容。',
    items: [
      '热帖基于点赞数、评论数、浏览量综合计算',
      '支持按周榜、月榜、总榜切换查看',
      '热榜数据带有缓存，定期刷新',
    ],
  },
  {
    id: 'profile',
    icon: '👤',
    title: '个人中心',
    desc: '管理个人信息和查看自己的活动记录。',
    items: [
      '编辑昵称、个性签名、院系等个人资料',
      '查看自己发布的帖子和评论历史',
      '查看收藏的帖子和关注的用户',
      '修改登录密码',
    ],
  },
]
</script>

<style scoped>
.guide-view {
  display: grid;
  gap: var(--space-8);
  padding: var(--space-8) 0 var(--space-16);
}

.guide-hero {
  padding: var(--space-10) var(--space-8);
  background: var(--color-surface);
  border-color: var(--color-divider);
}

.guide-hero h1 {
  margin: var(--space-2) 0 var(--space-3);
  font-size: var(--text-3xl);
  font-weight: 400;
  letter-spacing: 2px;
}

.guide-subtitle {
  color: var(--color-text-secondary);
  font-size: var(--text-base);
  margin: 0;
}

.guide-sections {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
  gap: var(--space-4);
}

.guide-card {
  padding: var(--space-6);
  background: var(--color-surface);
}

.guide-card-header {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  margin-bottom: var(--space-3);
}

.guide-icon {
  font-size: 28px;
  line-height: 1;
}

.guide-title {
  font-size: var(--text-lg);
  font-weight: 600;
  margin: 0;
  color: var(--color-text-primary);
}

.guide-desc {
  color: var(--color-text-secondary);
  font-size: var(--text-sm);
  line-height: var(--leading-normal);
  margin: 0 0 var(--space-3);
}

.guide-list {
  list-style: disc;
  padding-left: var(--space-5);
  margin: 0;
  display: grid;
  gap: var(--space-1);
}

.guide-list li {
  color: var(--color-text-secondary);
  font-size: var(--text-sm);
  line-height: var(--leading-normal);
}
</style>
