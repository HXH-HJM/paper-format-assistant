"""
使用示例：原文档保护机制演示

这个脚本演示了如何安全地格式化文档，确保原文档不受影响。
"""

from pathlib import Path
import tempfile
import shutil

# 添加项目根目录到路径
import sys
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.services.file_storage import file_storage
from app.services.document_formatter import FormatTask
from app.models import FormatRules, FontRule, ParagraphRule


def demo_safe_format():
    """
    演示安全的文档格式化流程
    
    流程：
    1. 模拟上传原文档
    2. 执行格式化（不修改原文档）
    3. 验证原文档未被修改
    """
    print("=" * 60)
    print("原文档保护机制演示")
    print("=" * 60)
    
    # 创建临时目录模拟上传场景
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        # Step 1: 模拟上传原文档
        print("\n[Step 1] 模拟上传原文档...")
        
        # 创建一个测试文档
        from docx import Document
        test_doc_path = temp_path / "test_original.docx"
        
        doc = Document()
        doc.add_heading("测试文档", 0)
        doc.add_paragraph("这是一份测试文档，用于演示原文档保护机制。")
        doc.add_paragraph("原始内容，未格式化。")
        doc.save(str(test_doc_path))
        
        # 记录原文件的哈希值，用于验证
        import hashlib
        with open(test_doc_path, 'rb') as f:
            original_hash = hashlib.md5(f.read()).hexdigest()
        
        print(f"  原文档路径: {test_doc_path}")
        print(f"  原文档哈希: {original_hash}")
        
        # 复制到 uploads 目录
        uploads_dir = project_root / "uploads" / "demo"
        uploads_dir.mkdir(parents=True, exist_ok=True)
        
        original_in_uploads = uploads_dir / test_doc_path.name
        shutil.copy(test_doc_path, original_in_uploads)
        print(f"  原文档已保存到: {original_in_uploads}")
        
        # Step 2: 执行格式化
        print("\n[Step 2] 执行格式化（不修改原文档）...")
        
        # 定义格式化规则
        format_rules = FormatRules(
            font=FontRule(
                font_name="宋体",
                font_size=12,
                is_bold=False
            ),
            paragraph=ParagraphRule(
                line_spacing=1.5,
                first_line_indent=2.0,
                alignment="left"
            ),
            paper_size="A4",
            margin_top=2.54,
            margin_bottom=2.54,
            margin_left=3.17,
            margin_right=3.17
        )
        
        # 执行格式化
        task = FormatTask(format_rules)
        output_id = task.execute(str(original_in_uploads), user_id="demo")
        
        print(f"  格式化任务完成")
        print(f"  输出文件ID: {output_id}")
        
        # Step 3: 验证原文档未被修改
        print("\n[Step 3] 验证原文档未被修改...")
        
        # 检查原文档哈希
        with open(original_in_uploads, 'rb') as f:
            current_hash = hashlib.md5(f.read()).hexdigest()
        
        if current_hash == original_hash:
            print("  ✅ 验证通过！原文档未被修改。")
        else:
            print("  ❌ 验证失败！原文档已被修改。")
        
        # 检查输出文件存在
        output_path = file_storage.get_formatted_path(output_id, "demo")
        if output_path and Path(output_path).exists():
            print(f"  ✅ 格式化后的文档已生成: {output_path}")
        else:
            print("  ❌ 格式化后的文档未找到。")
        
        # Step 4: 演示前端展示信息
        print("\n[Step 4] 前端展示信息示例...")
        print(f"  ┌─────────────────────────────────────────────────┐")
        print(f"  │ 📄 原文档预览              │ ✨ 格式化后预览       │")
        print(f"  │ 文件名: test_original.docx │ 文件名: formatted_... │")
        print(f"  │ 状态: ✅ 已保存，不受影响   │ 状态: ✅ 格式化完成   │")
        print(f"  └─────────────────────────────────────────────────┘")
    
    print("\n" + "=" * 60)
    print("演示完成！原文档保护机制工作正常。")
    print("=" * 60)


def demo_code_examples():
    """
    核心代码示例
    """
    print("\n" + "=" * 60)
    print("核心代码示例")
    print("=" * 60)
    
    code_example = '''
    # ============================================
    # 示例 1: 安全的文件保存
    # ============================================
    
    from app.services.file_storage import file_storage
    
    # 上传原文档
    file_id, file_path = await file_storage.save_original_document(file)
    
    # file_path 现在指向 uploads/ 目录中的文件
    # ⚠️ 这个文件绝对不应该被修改
    
    
    # ============================================
    # 示例 2: 在内存中格式化
    # ============================================
    
    from app.services.document_formatter import FormatTask
    
    # 创建格式化任务
    formatter = FormatTask(format_rules)
    
    # execute() 方法会：
    # 1. 读取原文档（只读）
    # 2. 在内存中处理格式化
    # 3. 保存到 outputs/ 目录（新文件）
    # 4. 返回输出文件的 ID
    output_id = formatter.execute(original_file_path, user_id)
    
    
    # ============================================
    # 示例 3: 前端显示
    # ============================================
    
    {
        "original": {
            "file_id": "xxx",
            "filename": "论文初稿.docx",
            "status": "已保存",
            "note": "原文档已安全保存，格式化不会影响此文件"
        },
        "formatted": {
            "file_id": "yyy",
            "filename": "格式化论文.docx",
            "status": "待生成"
        }
    }
    '''
    
    print(code_example)


if __name__ == "__main__":
    demo_safe_format()
    demo_code_examples()
