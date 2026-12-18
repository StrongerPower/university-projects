[返回项目目录](../../README.md)　/　视觉与数据分析

# 实习岗位与技能需求分析

清洗岗位名称和薪资单位，统计类别、技能频率与平均薪资，生成图表和 Markdown 报告。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 研究项目 | Python · Pandas · Matplotlib · Seaborn | [Main.py](Main.py) |

## 先分析本地样例

使用 Python 3.11 和独立虚拟环境。示例文件中的企业类型与数字均为虚构数据。

~~~sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python Main.py --csv example.csv
~~~

[输入文件](example.csv) 至少需要岗位名称、薪资范围、技能要求三列。技能用英文逗号分隔，日薪按每月 22 个工作日折算。输出包括岗位类别分布图、技能频率表和实习岗位市场分析报告。报告中的求职建议含固定文案，不能用作实际市场结论。

[Main.py](Main.py) 另保留历史网页采集函数。默认演示不访问招聘站点。旧网页结构与数据可用性未验证，建议只分析获准使用的本地数据。中文图表若缺字，可在脚本开头改用本机已有的中文字体。

## 归档核对

修复了原文件的语法错误，加入 6 行虚构输入。已做语法检查，未运行线上采集。
