"""
文档格式化路由
"""

from fastapi import APIRouter, HTTPException, Header, BackgroundTasks
from typing import Optional
import uuid

from app.models import FormatRules, TaskInfo, TaskStatus
from app.services.file_storage import file_storage
from app.services.document_formatter import FormatTask

router = APIRouter()

# 内存中存储任务状态（生产环境应使用 Redis）
tasks = {}


@router.post("/format/{file_id}", response_model=TaskInfo)
async def start_format_task(
    file_id: str,
    format_rules: FormatRules,
    background_tasks: BackgroundTasks,
    user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """
    启动文档格式化任务
    
    ⚠️ 核心功能：
    - 原文档不会被修改
    - 格式化结果保存到 outputs/ 目录
    
    Args:
        file_id: 原文档的文件ID
        format_rules: 格式化规则
    """
    # 1. 获取原文档路径
    original_path = file_storage.get_original_path(file_id, user_id)
    
    if not original_path:
        raise HTTPException(status_code=404, detail="原文档不存在")
    
    # 2. 创建任务
    task_id = str(uuid.uuid4())
    task_info = TaskInfo(
        task_id=task_id,
        status=TaskStatus.PENDING,
        original_file_id=file_id,
        progress=0
    )
    tasks[task_id] = task_info
    
    # 3. 在后台执行格式化（不影响原文档）
    def format_in_background():
        try:
            # 更新状态
            tasks[task_id].status = TaskStatus.PROCESSING
            
            # 创建格式化任务
            formatter = FormatTask(format_rules)
            
            # 执行格式化（内存中处理，原文档不变）
            output_id = formatter.execute(original_path, user_id)
            
            # 更新结果
            tasks[task_id].status = TaskStatus.COMPLETED
            tasks[task_id].output_file_id = output_id
            tasks[task_id].progress = 100
            
        except Exception as e:
            tasks[task_id].status = TaskStatus.FAILED
            tasks[task_id].error_message = str(e)
    
    background_tasks.add_task(format_in_background)
    
    return task_info


@router.get("/task/{task_id}", response_model=TaskInfo)
async def get_task_status(task_id: str):
    """
    查询任务状态
    """
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    return tasks[task_id]


@router.post("/format-sync/{file_id}")
async def format_document_sync(
    file_id: str,
    format_rules: FormatRules,
    user_id: Optional[str] = Header(None, alias="X-User-ID")
):
    """
    同步格式化文档（简单实现）
    
    ⚠️ 原文档不会被修改
    """
    # 获取原文档路径
    original_path = file_storage.get_original_path(file_id, user_id)
    
    if not original_path:
        raise HTTPException(status_code=404, detail="原文档不存在")
    
    try:
        # 执行格式化
        formatter = FormatTask(format_rules)
        output_id = formatter.execute(original_path, user_id)
        
        return {
            "success": True,
            "output_file_id": output_id,
            "message": "格式化完成，原文档未受影响"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
