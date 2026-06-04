import os
import subprocess

# 目录和文件配置
source_dir = "d5"
output_md = os.path.join(source_dir, "主权福音_第一部分_合并版.md")
output_epub = os.path.join(source_dir, "主权福音_第一部分.epub")

# 需要合并的文件列表，按顺序排列
files_to_merge = [
    "00_绪论_速成福音的危机.md",
    "01_第一章_福音的视角.md",
    "02_第二章_福音的靶心.md",
    "03_第三章_主权之下的赦罪.md",
    "04_第四章_主权性的悔改.md",
    "05_第五章_信心的实质.md",
    "06_第六章_效忠君王与婚约之爱.md",
    "07_第七章_跟随耶稣.md"
]

def merge_markdown_files():
    print(f"开始合并文件到: {output_md}")
    with open(output_md, 'w', encoding='utf-8') as outfile:
        # 添加书名和作者信息作为元数据（EPUB转换时会用到）
        outfile.write("---\n")
        outfile.write("title: 主权福音与传福音（第一部分）\n")
        outfile.write("author: 保守福音派神学家\n")
        outfile.write("language: zh-CN\n")
        outfile.write("---\n\n")
        
        for filename in files_to_merge:
            filepath = os.path.join(source_dir, filename)
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as infile:
                    content = infile.read()
                    outfile.write(content)
                    outfile.write("\n\n---\n\n")  # 文件之间的分隔符
                print(f"已合并: {filename}")
            else:
                print(f"警告: 找不到文件 {filepath}")

def convert_to_epub():
    print(f"\n开始使用 Pandoc 转换为 EPUB: {output_epub}")
    # 使用 pandoc 命令进行转换
    # 假设系统中已安装 pandoc
    cmd = [
        "pandoc",
        output_md,
        "-o", output_epub,
        "--toc",  # 生成目录
        "--toc-depth=2", # 目录层级
    ]
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("转换成功！EPUB 文件已生成。")
    except subprocess.CalledProcessError as e:
        print("转换失败！Pandoc 报错：")
        print(e.stderr)
    except FileNotFoundError:
        print("未找到 Pandoc，请确保系统已安装 Pandoc 并且已加入环境变量。")

if __name__ == "__main__":
    merge_markdown_files()
    convert_to_epub()
