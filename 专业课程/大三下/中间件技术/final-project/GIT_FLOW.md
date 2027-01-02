# Git 工作流

本仓库只管理大作业 `final-project`，不包含上级目录中的 lab1-lab6 独立实验文件。

## 分支约定

- `main`：稳定可提交版本。
- `develop`：日常整合分支。
- `feature/<name>`：具体功能或报告修改。

## 推荐流程

```bash
git switch develop
git switch -c feature/report-polish

# 修改、测试
git status
git add <files>
git commit -m "Polish final project report"

git switch develop
git merge --no-ff feature/report-polish
```

确认 `develop` 可运行后再合入 `main`：

```bash
git switch main
git merge --no-ff develop
```

## 当前验收命令

```bash
cd backend
go test ./...

cd ../dashboard
npm run build
```

## 建议提交信息

- `Add final project Go workflow backend`
- `Connect dashboard to workflow api`
- `Document final project workflow`
- `Polish final project report`
