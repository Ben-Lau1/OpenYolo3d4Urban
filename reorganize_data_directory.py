import os
import shutil
from pathlib import Path

def create_dataset_links(source_root, target_root):
    """
    根据更新后的源目录结构（含 birmingham_block_0_00 等）建立软链接。
    """
    src_path = Path(source_root).resolve()
    tgt_path = Path(target_root).resolve()

    if not src_path.exists():
        print(f"错误: 源目录 {src_path} 不存在。")
        return

    print(f"源目录: {src_path}")
    print(f"目标目录: {tgt_path}")
    print("-" * 30)

    # 遍历源目录下的每一个场景文件夹
    for scene_dir in src_path.iterdir():
        if not scene_dir.is_dir():
            continue

        scene_name = scene_dir.name
        target_scene_dir = tgt_path / scene_name
        
        # 创建目标场景文件夹
        if not target_scene_dir.exists():
            target_scene_dir.mkdir(parents=True)

        print(f"正在处理场景: {scene_name}")

        # ==========================================
        # 1. 处理 color 和 depth (直接对应，无需改名)
        # ==========================================
        for folder_name in ['color', 'depth']:
            src_folder = scene_dir / folder_name
            tgt_link = target_scene_dir / folder_name

            if src_folder.exists(): # 这里的 exists 会跟随软链，如果原软链断了会返回 False
                if tgt_link.exists() or tgt_link.is_symlink():
                    if tgt_link.is_dir() and not tgt_link.is_symlink():
                        shutil.rmtree(tgt_link)
                    else:
                        tgt_link.unlink()
                # 建立链接: Target/color -> Source/color
                tgt_link.symlink_to(src_folder)
            else:
                print(f"  [跳过] 没找到源文件夹: {folder_name}")

        # ==========================================
        # 2. 处理 pose -> poses (注意改名！)
        # ==========================================
        # 源目录叫 'pose' (单数)，目标目录需要 'poses' (复数)
        src_pose = scene_dir / "pose"
        tgt_pose = target_scene_dir / "poses"

        if src_pose.exists():
            if tgt_pose.exists() or tgt_pose.is_symlink():
                 if tgt_pose.is_dir() and not tgt_pose.is_symlink():
                    shutil.rmtree(tgt_pose)
                 else:
                    tgt_pose.unlink()
            
            tgt_pose.symlink_to(src_pose)
        else:
            print(f"  [跳过] 没找到源 pose 文件夹")

        # ==========================================
        # 3. 处理 intrinsic/intrinsic_color.txt -> intrinsics.txt
        # ==========================================
        # 源路径: scene/intrinsic/intrinsic_color.txt
        # 目标路径: scene/intrinsics.txt
        src_intrinsics_file = scene_dir / "intrinsic" / "intrinsic_color.txt"
        tgt_intrinsics_file = target_scene_dir / "intrinsics.txt"

        if src_intrinsics_file.exists():
            if tgt_intrinsics_file.exists() or tgt_intrinsics_file.is_symlink():
                tgt_intrinsics_file.unlink()
            
            tgt_intrinsics_file.symlink_to(src_intrinsics_file)
        else:
            print(f"  [警告] 没找到内参文件: intrinsic/intrinsic_color.txt")

        # ==========================================
        # 4. 处理 ply 文件
        # ==========================================
        ply_name = f"{scene_name}.ply"
        src_ply = scene_dir / ply_name
        tgt_ply = target_scene_dir / ply_name

        if src_ply.exists():
            if tgt_ply.exists() or tgt_ply.is_symlink():
                tgt_ply.unlink()
            tgt_ply.symlink_to(src_ply)
        else:
            print(f"  [警告] 没找到点云文件: {ply_name}")

    print("-" * 30)
    print("处理完成。")

if __name__ == "__main__":
    # --- 请修改这里 ---
    # 你的源数据根目录 (包含 birmingham_block_0_00 等文件夹的那个目录)
    original_data_path = "./data/SENSATURBAN_SCANS" 
    
    # 你想输出的目标目录
    new_data_path = "./data/dataset"

    create_dataset_links(original_data_path, new_data_path)