"""
单个场景测试脚本 - 用于测试SENSATURBAN数据集
"""
from utils import OpenYolo3D
import os
import sys

def main():
    # 配置路径
    config_path = "pretrained/config_sensaturban.yaml"
    scene_name = "birmingham_block_0_00"  # 可以修改为其他场景名称
    dataset_path = "./data/dataset"
    scene_path = os.path.join(dataset_path, scene_name)
    depth_scale = 1000.0  # 根据实际深度图格式调整（SENSATURBAN通常为1000.0）
    
    # 检查场景路径是否存在
    if not os.path.exists(scene_path):
        print(f"错误: 场景路径不存在: {scene_path}")
        print(f"请检查数据是否已经组织好")
        sys.exit(1)
    
    print(f"=" * 60)
    print(f"OpenYOLO3D - SENSATURBAN 单场景测试")
    print(f"=" * 60)
    print(f"场景路径: {scene_path}")
    print(f"配置文件: {config_path}")
    print(f"深度缩放: {depth_scale}")
    print(f"=" * 60)
    
    try:
        # 初始化模型
        print("\n[1/3] 正在加载模型...")
        openyolo3d = OpenYolo3D(config_path)
        print("✓ 模型加载完成")
        
        # 进行预测
        print(f"\n[2/3] 正在处理场景: {scene_name}")
        prediction = openyolo3d.predict(
            path_2_scene_data=scene_path,
            depth_scale=depth_scale,
            datatype="point cloud",  # 或者 "mesh"，取决于你的.ply文件类型
            # text=["building", "tree", "vehicle"]  # 可选：覆盖配置文件中的text_prompts
        )
        print("✓ 预测完成")
        
        # 保存结果
        print(f"\n[3/3] 正在保存结果...")
        output_dir = "./outputs"
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"{scene_name}_result.ply")
        openyolo3d.save_output_as_ply(output_path)
        print(f"✓ 结果已保存到: {output_path}")
        
        print(f"\n{'=' * 60}")
        print("处理完成！")
        print(f"{'=' * 60}")
        
    except Exception as e:
        print(f"\n错误: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

