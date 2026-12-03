// 作品集数据（双语）。5 大板块 → 点击展开作品详情。
// 纯数据驱动：增删板块 / 作品只改本文件，Works.jsx 仅负责渲染。
//
// 板块字段：
//   id        唯一标识（用于 framer layoutId 共享元素动画）
//   no        编号 '01'…'05'
//   title     板块标题
//   tagline   索引行右侧一句话
//   items[]   扁平作品列表：{ name, meta?, tags?, link? }
//             点击 item 弹出全屏详情，可补充可选媒体/文案字段：
//             { image?, video?, year?, desc? }（缺省时媒体用占位、简介回退 meta/标签）
//   groups[]  分组作品（与 items 二选一）：{ heading, items: string[] }
//   awards[]  奖项 chip（可选）
//   footer    底部技术/备注一行（可选）

export interface WorkListItem {
  name: string
  meta?: string
  tags?: string[]
  link?: string
  slug?: string
}

export interface WorkGroup {
  heading: string
  items: string[]
}

export interface WorkSection {
  id: string
  no: string
  title: string
  tagline: string
  items?: WorkListItem[]
  groups?: WorkGroup[]
  awards?: string[]
  footer?: string
}

export interface WorksLang {
  title: string
  closeLabel: string
  openLabel: string
  hint: string
  awardsLabel: string
  visitLabel: string
  detailPlaceholder: string
  phImageLabel: string
  phButtonLabel: string
  countLabel: (n: number) => string
  sections: WorkSection[]
}

export const WORKS: WorksLang = {
  title: 'Works',
  closeLabel: 'Back',
  openLabel: 'Explore',
  hint: 'Keep scrolling',
  awardsLabel: 'Awards',
  visitLabel: 'View project',
  detailPlaceholder: 'Details coming soon.',
  phImageLabel: 'Image / Video',
  phButtonLabel: 'Link',
  countLabel: (n) => `${n} works`,
  sections: [
    {
      id: 'agents',
      no: '01',
      title: 'AI Agents & Automation',
      tagline: 'Claude API · tool use · n8n',
      items: [
        {
          name: 'Nordpay Ops Agent',
          meta: 'LLM ops assistant',
          tags: ['Claude tool use', 'FastAPI', 'n8n'],
          link: 'https://github.com/AdamBusinessAnalyst/nordpay-ops-agent',
          slug: 'nordpay-ops-agent',
        },
        {
          name: 'AI CSV / Excel Cleaner',
          meta: 'Python CLI',
          tags: ['Claude API', 'pandas'],
          link: 'https://github.com/AdamBusinessAnalyst/csv-cleaner',
          slug: 'csv-cleaner',
        },
        { name: 'X → LinkedIn Rewriter', meta: 'n8n + Python', tags: ['Claude API', 'n8n'], slug: 'x-linkedin-poster' },
      ],
      footer: 'Python · Claude API · n8n · FastAPI · SQL',
    },
    {
      id: 'analysis',
      no: '02',
      title: 'Data Analysis',
      tagline: 'Questions answered with data',
      items: [
        {
          name: 'Does QA coaching reduce repeat contacts?',
          meta: 'Difference-in-differences',
          tags: ['pandas', 'Plotly', 'DAX'],
          link: 'https://github.com/AdamBusinessAnalyst/cc-analytics',
          slug: 'cc-analytics',
        },
        {
          name: 'POS support call drivers',
          meta: 'Where agent time goes',
          tags: ['pandas'],
          link: 'https://github.com/AdamBusinessAnalyst/POS-Support-Call-Driver-Analysis',
          slug: 'pos-call-drivers',
        },
        {
          name: 'Vinted visibility in AI search',
          meta: 'AEO analysis',
          tags: ['SQL'],
          link: 'https://github.com/AdamBusinessAnalyst/Vinted-Visibility-in-AI-Search-An-AEO-Analysis-for-Men-s-Blazers',
          slug: 'vinted-aeo',
        },
      ],
      footer: 'All datasets in these projects are synthetic or public',
    },
    {
      id: 'products',
      no: '03',
      title: 'Data Products',
      tagline: 'Pipelines · dashboards · tools',
      items: [
        {
          name: 'Lithuania housing prices dashboard',
          meta: 'Live site',
          tags: ['DuckDB', 'Pydantic', 'Cloudflare'],
          link: 'https://lt-property-prices.property-prices.workers.dev',
          slug: 'lt-property-prices',
        },
        {
          name: 'Excel Data Quality Autocheck',
          meta: 'Python tool',
          tags: ['pandas'],
          link: 'https://github.com/AdamBusinessAnalyst/Excel-Data-Quality-Autocheck',
          slug: 'excel-autocheck',
        },
      ],
    },
    {
      id: 'learning',
      no: '04',
      title: 'Certificates & Practice',
      tagline: 'IBM Data Analyst',
      items: [
        {
          name: 'IBM Data Analyst Professional Certificate',
          meta: 'Capstone',
          tags: ['Coursera'],
          link: 'https://github.com/AdamBusinessAnalyst/IBM-Data-Analytics',
          slug: 'ibm-capstone',
        },
        {
          name: 'Pandas data science tasks',
          meta: 'Practice set',
          tags: ['pandas'],
          link: 'https://github.com/AdamBusinessAnalyst/Pandas-Data-Science-Tasks',
        },
      ],
    },
  ],
}

// Optional full-height cover per section, in public/works/covers/<id>.jpg. Missing covers show a numbered gradient.
export const SECTION_COVERS: Record<string, string> = {}

// 统计一个板块的作品数（items 或 groups 求和），用于索引行 hover 显示
export function sectionCount(section: WorkSection): number {
  if (section.items) return section.items.length
  if (section.groups) return section.groups.reduce((n, g) => n + g.items.length, 0)
  return 0
}
