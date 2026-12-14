# 巴菲特研究

[English](README.md) · [在线阅读](https://runchengxie.github.io/buffett-research/zh/)

苹果对组合收益影响多大？我按伯克希尔股东信披露的持仓做了模拟，等一年再买。2018 至 2023 年，按披露市值加权，100 美元变成 205.39 美元，等权买入得到 163.85 美元。剔除苹果后，等权组合反超。两组都按税前收益计算。

- [买价、拆股与持股数](docs/studies.zh-CN.md)
- [重仓股的变化](docs/holdings.zh-CN.md)
- [苹果对组合收益的影响](docs/weights.zh-CN.md)
- [伯克希尔清仓后，股价怎么走](docs/exits.zh-CN.md)
- [长期持股与卖出可口可乐的选择](docs/decades.zh-CN.md)

## 复算

在仓库根目录用 Python 3.11 或更新版本执行以下命令。两步都可以离线完成。

```sh
python3 -m unittest
python3 scripts/study.py docs/financial-rows.json "${DATA_ROOT:-$HOME/data}/buffett-research/study"
```

[财务数据表](docs/financial-rows.json)摘录了[伯克希尔股东信](https://www.berkshirehathaway.com/letters/letters.html)里的部分数字。表中编号对应转录版本和行号，和 PDF 页码无关。各篇末尾列出复算命令，模拟收益还需另行下载行情。[方法说明](docs/methods.zh-CN.md)介绍了原件核对和估值练习。

## 阅读站

使用 Node.js 24，依次运行 `npm ci --ignore-scripts` 和 `npm run build`。用 `python3 -m http.server 8136 --directory _site` 在本机预览。主分支更新后，GitHub Actions 会自动发布。
