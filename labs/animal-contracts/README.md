[返回项目目录](../../README.md)　/　课程实验与练习

# 动物孵化与所有权合约

以虚拟动物演示所有权映射、等级条件、喂养和按地址查询。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 课程实验 | Solidity 0.4.x · 合约继承 | [AnimalHelper.sol](AnimalHelper.sol) |

## 阅读与试验

将本目录的四个 .sol 文件放在同一编译项目中，选用与 pragma ^0.4.19 兼容的 0.4.x 编译器，从 [AnimalHelper.sol](AnimalHelper.sol) 开始编译。限定在本地虚拟机中使用临时账户。

[AnimalIncubators_prc3.sol](AnimalIncubators_prc3.sol) 定义动物、所有者和就绪时间。[AnimalFeeding_prc3.sol](AnimalFeeding_prc3.sol) 处理喂养条件。辅助合约提供按所有者查询、改名和修改属性的方法。归档选用第四阶段源码，省去重复阶段和编译产物。老版本语法及权限逻辑仅供课程演示。

## 归档核对

已检查四份合约之间的 import 关系，未执行链上部署。
