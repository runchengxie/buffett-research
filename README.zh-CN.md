# 巴菲特研究

[English](README.md) · [在线阅读](https://runchengxie.github.io/buffett-research/zh/)

如果每年照着伯克希尔股东信里的前十五大持仓买股票，按持仓市值分配和等额买入，哪种赚得多？

我等到每个财年结束满一年才用那一年的持仓表。2018 至 2023 年，起初的 100 美元按市值分配变成了 205.39 美元，等额分配变成了 163.85 美元。把苹果从两组里都去掉，等额分配反而领先。模拟将股息再投入，未扣税费。

- [买价、拆股与持股数](docs/studies.zh-CN.md)
- [跟投前五大持仓，限制苹果的权重](docs/holdings.zh-CN.md)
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
