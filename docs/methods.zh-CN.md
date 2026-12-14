# 复算和练习

[English](methods.md) · [研究稿](studies.zh-CN.md) · [首页](../README.zh-CN.md)

## 先自己估价

打开本地生成的 lab.zh-CN.html，输入你愿意付的市盈率。练习采用[精密铸件 2015 年 5 月 28 日提交的年报](https://www.sec.gov/Archives/edgar/data/79958/000007995815000035/0000079958-15-000035-index.htm)。输入判断后再看[谈判经过](https://www.sec.gov/Archives/edgar/data/79958/000119312515313151/d54109dprem14a.htm)。巴菲特在 7 月 9 日向卖方报价，伯克希尔到 [8 月 10 日](https://www.berkshirehathaway.com/news/aug1015.pdf)才公布交易。报价日的检索结果看不到这份公告。

检索只覆盖[十条中英文关键词摘记](evidence.json)。程序先按日期排除未来资料，再用剩余记录计算 TF-IDF 余弦相似度，最多显示五条。中文按相邻双字切分，英文按单词切分。它会漏掉同义词，单字也不能检索。资料日期采用公告、提交或网页所示日期，精度限于天。摘要是编者后来写的，历史网页可能经过修订。答案与未来材料存放在同一离线文件里，日期限制只作用于检索。程序不调用生成模型，也没有连接其他项目的数据库。

## 原件与缺口

2026 年 12 月 14 日核对了 [Wesco 官网](https://www.berkshirehathaway.com/wesco/WescoHome.html)和 [The Oracle’s Classroom 目录](https://theoraclesclassroom.com/archives/)。[清单](sources.json)列出 52 份 PDF，共 2,285 页，哈希各不相同。

- 蓝筹印花 12 份，覆盖 1970 至 1979 年。1974 和 1976 年各保留两份，内容可能重叠。
- Wesco 官网有芒格从 1997 至 2009 年写的 13 封股东信。另存 26 份第三方档案，其中包括会议报道和再保险协议。按文件名年份计，1970 至 2010 年间还缺 1979 至 1983 年、1989 年和 1995 年。股东信也不能替代完整年报。
- 可口可乐 1988 年年报一份。引用页码按 PDF 阅读器计。

三份没有文字层的扫描件共 86 页。OCR 生成检索副本，1996 年 Wesco 第 43 页经目视核对为空白。校验值只能确认副本一致，未逐页校订。原件保存在 originals，扫描件识别文本放在 ocr。

## 计算说明

持仓来自[巴菲特资料库固定版本](https://github.com/runchengxie/buffett-archive/tree/4a242ecff90bd3ab472bd9b73f8ec1e27226f5f0/library/letters)。在工作区中保留这份 Git 历史。若资料库另建了无历史副本，需先核对文件内容，再更新程序中的版本。林奇材料只引用[固定版本](https://github.com/runchengxie/lynch-archive/tree/e9d776c314a6683ec59115ad3f1fa08f26357f5c)，不复制原书。

positions.csv 记录年末持仓。bridge.csv 只列相邻年份都出现的公司，股数按当年拆股校正。公司代码是研究标识。两张表的成本和市值均以千美元计，浮盈变化等于市值变化减成本变化。float.csv 以百万美元计。默认假设收益率为 4%，使用 --rate 可另行设定。不同脚本写入同一目录时会更新同名结果。

两笔石油股退出以 2014 年末为起点。年度回报来自[埃克森美孚和 SPY](https://totalrealreturns.com/n/XOM,SPY)及[康菲石油](https://totalrealreturns.com/n/COP)。逐年复投股息，未计个人税费和交易成本。年度百分数取两位小数，累计值有舍入误差。

## 运行

使用 Python 3.11 或更新版本和 Git，从仓库根目录执行。下载原件还需要 curl，扫描件识别需要 Poppler 与 Tesseract 英语识别包。已有原件时，省略 --fetch 只校验本机文件。浏览器测试需要 Playwright 与 Chromium。

```sh
root="${DATA_ROOT:?}/investment-research"
python3 scripts/sources.py "$root" --fetch --ocr
python3 scripts/study.py "${CODE_ROOT:?}/buffett-archive" "$root/study"
python3 scripts/cases.py
python3 scripts/lab.py "$root"
python3 -m unittest
node tests/browser.cjs "$root/lab.zh-CN.html"
```
