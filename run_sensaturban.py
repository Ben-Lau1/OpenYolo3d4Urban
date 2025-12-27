"""
批量处理SENSATURBAN数据集的所有场景
"""
from utils import OpenYolo3D
import os
from tqdm import tqdm
import argparse

def main():
    parser = argparse.ArgumentParser(description='批量处理SENSATURBAN数据集')
    parser.add_argument('--config', type=str, default='pretrained/config_sensaturban.yaml',
                        help='配置文件路径')
    parser.add_argument('--dataset_path', type=str, default='./data/dataset',
                        help='数据集路径')
    parser.add_argument('--output_dir', type=str, default='./outputs',
                        help='输出目录')
    parser.add_argument('--depth_scale', type=float, default=1000.0,
                        help='深度图缩放因子')
    parser.add_argument('--scene', type=str, default=None,
                        help='只处理指定的场景（可选）')
    parser.add_argument('--datatype', type=str, default='point cloud',
                        choices=['point cloud', 'mesh'],
                        help='点云数据类型')
    
    args = parser.parse_args()
    
    # 检查路径
    if not os.path.exists(args.dataset_path):
        print(f"错误: 数据集路径不存在: {args.dataset_path}")
        return
    
    if not os.path.exists(args.config):
        print(f"错误: 配置文件不存在: {args.config}")
        return
    
    os.makedirs(args.output_dir, exist_ok=True)
    
    # 获取所有场景目录
    if args.scene:
        scene_names = [args.scene]
    else:
        scene_names = [d for d in os.listdir(args.dataset_path) 
                      if os.path.isdir(os.path.join(args.dataset_path, d))]
        scene_names.sort()
    
    print(f"=" * 60)
    print(f"OpenYOLO3D - SENSATURBAN 批量处理")
    print(f"=" * 60)
    print(f"数据集路径: {args.dataset_path}")
    print(f"配置文件: {args.config}")
    print(f"输出目录: {args.output_dir}")
    print(f"深度缩放: {args.depth_scale}")
    print(f"数据类型: {args.datatype}")
    print(f"找到 {len(scene_names)} 个场景")
    print(f"=" * 60)
    
    # 初始化模型
    print("\n正在加载模型...")
    openyolo3d = OpenYolo3D(args.config)
    print("✓ 模型加载完成\n")
    
    # 处理每个场景
    success_count = 0
    fail_count = 0
    failed_scenes = []
    
    for scene_name in tqdm(scene_names, desc="处理场景"):
        scene_path = os.path.join(args.dataset_path, scene_name)
        
        if not os.path.exists(scene_path):
            print(f"\n[跳过] 场景路径不存在: {scene_path}")
            fail_count += 1
            failed_scenes.append(scene_name)
            continue
        
        try:
            # 检查必要文件是否存在
            required_files = [
                os.path.join(scene_path, "poses"),
                os.path.join(scene_path, "color"),
                os.path.join(scene_path, "depth"),
                os.path.join(scene_path, "intrinsics.txt")
            ]
            if not all(os.path.exists(f) for f in required_files):
                print(f"\n[跳过] {scene_name}: 缺少必要文件")
                fail_count += 1
                failed_scenes.append(scene_name)
                continue
            
            # 查找ply文件
            ply_files = [f for f in os.listdir(scene_path) if f.endswith('.ply')]
            if not ply_files:
                print(f"\n[跳过] {scene_name}: 未找到.ply文件")
                fail_count += 1
                failed_scenes.append(scene_name)
                continue
            
            # 进行预测
            prediction = openyolo3d.predict(
                path_2_scene_data=scene_path,
                depth_scale=args.depth_scale,
                datatype=args.datatype
            )
            
            # 保存结果
            output_path = os.path.join(args.output_dir, f"{scene_name}_result.ply")
            openyolo3d.save_output_as_ply(output_path)
            success_count += 1
            
        except Exception as e:
            print(f"\n[失败] {scene_name}: {str(e)}")
            fail_count += 1
            failed_scenes.append(scene_name)
            import traceback
            traceback.print_exc()
            continue
    
    # 打印总结
    print(f"\n{'=' * 60}")
    print("处理完成！")
    print(f"{'=' * 60}")
    print(f"成功: {success_count} 个场景")
    print(f"失败: {fail_count} 个场景")
    if failed_scenes:
        print(f"失败的场景: {', '.join(failed_scenes[:10])}{'...' if len(failed_scenes) > 10 else ''}")
    print(f"结果保存在: {args.output_dir}")
    print(f"{'=' * 60}")

if __name__ == "__main__":
    main()

