# 文档规范

## 通用原则

1. **所有文档用 Markdown 编写**，禁止直接在仓库放 Word 文档
2. **图表源文件必须提交**，不只是导出的图片
3. **文档和代码同仓库管理**，同步更新

## 文件命名

- 用小写字母和连字符:`use-cases.md`、`state-diagram.md`
- 禁止中文文件名、空格、大写


## 图表

- **UML 图**优先用 **PlantUML**(纯文本，git 友好，可 diff)
- **架构图、流程图**可用 **draw.io**(`.drawio` 文件)，导出为 PNG 同目录存放
- **UI 原型**用 **Figma** 或 **draw.io**，导出 PNG 嵌入文档
- 所有图源文件放在 `docs/diagrams/`，文件名与引用它的文档对应

### PlantUML 示例

`docs/diagrams/login-state.puml`:

```plantuml
@startuml
[*] --> 未登录
未登录 --> 已登录 : 登录成功
已登录 --> 未登录 : 登出
已登录 --> 已封禁 : 被管理员封禁
已封禁 --> 未登录 : 解禁
@enduml
```

在文档中嵌入:

```markdown
![登录状态图](../diagrams/login-state.png)

> 源文件:[login-state.puml](../diagrams/login-state.puml)
```

## 标题层级

- 一个文档只有一个一级标题(`#`)
- 从 `##` 开始组织章节，不跳级


## 链接

- 内部链接用相对路径:`[Git 规范](../specs/git-workflow.md)`
- 外部链接注明出处

## 文档评审流程

1. 作者在 feature 分支上写文档
2. 发起 PR，PR 标题前缀 `docs:`
3. 至少 1 名其他成员 review
4. 合并到 `dev`
5. Review 前合并到 `main`