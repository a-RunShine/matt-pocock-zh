---
name: architect
description: "在写代码前先勾勒类型、签名和模块结构，并在实现填充过程中持续参与把关。用于 /architect、'architect this'、'design this'，或直接动手写代码容易把形态定死的非平凡改动。"
disable-model-invocation: true
---

# Architect

在编写代码之前，先追踪改动触及的每一个系统，然后为其勾勒两种不同的形态（类型、签名、模块边界），并选择满足以下条件的那一种：每份状态只有一个归属者、每项任务只有一种做法，且调用方需要了解的内容最少。如果变通方案反复出现，就重新设计，而不是打补丁。

对于大型或存在争议的设计，请运行 **arena** skill，而不是独自勾勒。
