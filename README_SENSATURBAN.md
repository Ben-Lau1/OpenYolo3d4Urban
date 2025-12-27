# SENSATURBAN数据集运行指南

本文档说明如何使用OpenYOLO3D在SENSATURBAN数据集上运行推理。

## 1. 数据组织

数据应该已经按照以下结构组织好：

```
./data/dataset/
  └── birmingham_block_0_00/
      ├── poses/              # 相机姿态文件夹
      │   ├── 0.txt
      │   ├── 1.txt
      │   └── ...
      ├── color/              # RGB图像文件夹
      │   ├── 0.jpg
      │   ├── 1.jpg
      │   └── ...
      ├── depth/              # 深度图文件夹
      │   ├── 0.png
      │   ├── 1.png
      │   └── ...
      ├── intrinsics.txt      # 相机内参
      └── birmingham_block_0_00.ply  # 点云文件
  └── ...
```

## 2. 配置文件

配置文件位于：`pretrained/config_sensaturban.yaml`

**重要参数说明：**

- `depth_scale`: 深度图缩放因子。SENSATURBAN数据集通常使用1000.0（毫米到米的转换）
  - 如果深度图是毫米单位存储，使用 1000.0
  - 如果深度图是米单位存储，使用 1.0
  - 如果不确定，可以先用1000.0测试，如果结果不正常再调整

- `text_prompts`: 要检测的物体类别列表。可以根据你的需求修改，例如：
  - 城市物体：`["building", "road", "vehicle", "tree", "person"]`
  - 室内物体：`["chair", "table", "bed", "sofa"]`
  - 可以添加任何YOLO-World能理解的类别名称

- `frequency`: 图像采样频率
  - `1` = 使用所有帧（最准确，但较慢）
  - `5` = 每5帧使用1帧（速度与精度平衡）
  - `10` = 每10帧使用1帧（更快，但可能精度稍低）

## 3. 运行方式

### 方式1：单场景测试（推荐先测试）

```bash
# 激活conda环境（如果还没有激活）
conda activate openyolo3d

# 运行单个场景测试
python test_sensaturban_single.py
```

如果需要测试其他场景，可以修改脚本中的 `scene_name` 变量。

### 方式2：批量处理所有场景

```bash
# 处理所有场景
python run_sensaturban.py

# 只处理指定的场景
python run_sensaturban.py --scene birmingham_block_0_00

# 自定义输出目录
python run_sensaturban.py --output_dir ./my_outputs

# 调整深度缩放因子（如果默认值不对）
python run_sensaturban.py --depth_scale 1000.0

# 如果ply文件是mesh格式，使用mesh类型
python run_sensaturban.py --datatype mesh
```

更多参数选项：
```bash
python run_sensaturban.py --help
```

## 4. 输出结果

结果将保存为PLY格式的点云文件，默认保存在 `./outputs/` 目录下：
- 单个场景：`outputs/birmingham_block_0_00_result.ply`
- 批量处理：`outputs/{scene_name}_result.ply`

可以使用支持PLY格式的查看器（如CloudCompare、MeshLab）查看结果。

## 5. 常见问题

### Q1: 深度图格式不确定？

A: 可以先用默认的 `depth_scale: 1000.0` 测试。如果结果异常（例如物体距离明显不对），可以尝试：
- 如果是16位深度图：尝试 `6553.5`
- 如果是米单位：尝试 `1.0`
- 如果深度值范围在0-1之间：尝试更大的值如 `10000.0`

### Q2: 处理速度太慢？

A: 可以调整以下参数：
- 增加 `frequency` 值（例如从1改为5或10）
- 减少 `text_prompts` 中的类别数量
- 使用GPU加速（确保CUDA可用）

### Q3: 检测不到某些物体？

A: 可以尝试：
- 在 `text_prompts` 中添加更多相关的类别名称
- 降低 `network2d.th` 阈值（例如从0.1改为0.05）
- 使用更具体的类别名称（例如 "car" 而不是 "vehicle"）

### Q4: 内存不足？

A: 可以：
- 增加 `frequency` 值以减少处理的图像数量
- 减少 `topk` 值
- 如果场景太大，考虑将场景分割成多个部分

## 6. 参数调优建议

根据SENSATURBAN数据集的特点（城市场景、室外场景），推荐的参数设置：

```yaml
openyolo3d:
  frequency: 5                    # 城市场景通常帧数较多，可以使用采样
  vis_depth_threshold: 0.1        # 室外场景可以使用稍大的阈值
  depth_scale: 1000.0            # 根据实际深度图格式调整
```

```yaml
network2d:
  text_prompts: ["building", "road", "vehicle", "tree", "person", ...]  # 根据需求自定义
  th: 0.1                        # 可以从0.05到0.2之间尝试
  nms: 0.3                       # NMS阈值，通常0.3比较合适
```

## 7. 下一步

如果单场景测试成功，你可以：
1. 批量处理所有场景
2. 根据结果调整参数（类别列表、阈值等）
3. 使用结果进行进一步的分析或可视化

