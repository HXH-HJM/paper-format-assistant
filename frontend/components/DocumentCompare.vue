<template>
  <div class="document-compare-container">
    <!-- 上传区域 -->
    <el-upload
      class="upload-section"
      drag
      :action="uploadUrl"
      :before-upload="handleBeforeUpload"
      :on-success="handleUploadSuccess"
      :on-error="handleUploadError"
      accept=".docx"
    >
      <el-icon class="el-icon--upload"><upload-filled /></el-icon>
      <div class="el-upload__text">
        拖拽文件到此处，或 <em>点击上传</em>
      </div>
      <template #tip>
        <div class="el-upload__tip">
          支持 .docx 格式，文件大小不超过 50MB
        </div>
      </template>
    </el-upload>

    <!-- 双预览区域 -->
    <div v-if="originalFile" class="preview-container">
      <!-- 原文档预览 -->
      <div class="preview-panel">
        <div class="panel-header">
          <span class="panel-title">📄 原文档（原始版本）</span>
          <el-tag type="info" size="small">只读</el-tag>
        </div>
        <div class="preview-area">
          <p class="file-info">文件名：{{ originalFile.filename }}</p>
          <p class="file-info">文件大小：{{ formatFileSize(originalFile.file_size) }}</p>
          <p class="file-info file-path">路径：{{ originalFile.file_path }}</p>
          <el-alert
            title="原文档已安全保存，格式化操作不会影响此文件"
            type="success"
            :closable="false"
            show-icon
          />
        </div>
        <div class="panel-actions">
          <el-button type="primary" plain @click="downloadOriginal">
            下载原文档
          </el-button>
        </div>
      </div>

      <!-- 格式化后文档预览 -->
      <div class="preview-panel">
        <div class="panel-header">
          <span class="panel-title">✨ 格式化后文档</span>
          <el-tag v-if="formattedFile" type="success" size="small">新文件</el-tag>
        </div>
        <div class="preview-area">
          <template v-if="formattedFile">
            <p class="file-info">文件名：{{ formattedFile.filename }}</p>
            <p class="file-info">文件大小：{{ formatFileSize(formattedFile.file_size) }}</p>
            <el-alert
              title="格式化完成！原文档未受影响。"
              type="success"
              :closable="false"
              show-icon
            />
          </template>
          <template v-else-if="isProcessing">
            <el-progress :percentage="progress" status="success" />
            <p class="processing-text">正在格式化...</p>
          </template>
          <template v-else>
            <p class="placeholder-text">请选择格式化规则后开始格式化</p>
          </template>
        </div>
        <div class="panel-actions">
          <el-button 
            v-if="formattedFile" 
            type="success" 
            @click="downloadFormatted"
          >
            下载格式化文档
          </el-button>
        </div>
      </div>
    </div>

    <!-- 格式化规则配置 -->
    <div v-if="originalFile" class="format-rules-section">
      <h3>格式化规则</h3>
      <el-form :model="formatRules" label-width="120px">
        <el-form-item label="正文字体">
          <el-input v-model="formatRules.font.font_name" placeholder="如：宋体" />
        </el-form-item>
        <el-form-item label="正文字号">
          <el-input-number v-model="formatRules.font.font_size" :min="8" :max="72" />
        </el-form-item>
        <el-form-item label="行距">
          <el-input-number v-model="formatRules.paragraph.line_spacing" :min="1" :max="3" :step="0.1" />
        </el-form-item>
        <el-form-item label="纸张大小">
          <el-select v-model="formatRules.paper_size">
            <el-option label="A4" value="A4" />
            <el-option label="Letter" value="Letter" />
          </el-select>
        </el-form-item>
      </el-form>
      
      <div class="action-buttons">
        <el-button type="primary" size="large" @click="startFormat" :loading="isProcessing">
          开始格式化
        </el-button>
        <el-button size="large" @click="reset">重置</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import axios from 'axios'

// API 地址
const uploadUrl = '/api/upload'

// 文件状态
const originalFile = ref(null)
const formattedFile = ref(null)
const isProcessing = ref(false)
const progress = ref(0)

// 格式化规则
const formatRules = reactive({
  font: {
    font_name: '宋体',
    font_size: 12,
    is_bold: false,
    is_italic: false
  },
  paragraph: {
    line_spacing: 1.5,
    first_line_indent: 2.0,
    alignment: 'left'
  },
  paper_size: 'A4',
  margin_top: 2.54,
  margin_bottom: 2.54,
  margin_left: 3.17,
  margin_right: 3.17
})

// 上传前检查
const handleBeforeUpload = (file) => {
  const isDocx = file.name.endsWith('.docx')
  const isLt50M = file.size / 1024 / 1024 < 50
  
  if (!isDocx) {
    ElMessage.error('只能上传 .docx 格式的文件！')
    return false
  }
  if (!isLt50M) {
    ElMessage.error('文件大小不能超过 50MB！')
    return false
  }
  return true
}

// 上传成功
const handleUploadSuccess = (response) => {
  originalFile.value = {
    file_id: response.file_id,
    filename: response.original_filename,
    file_path: response.file_path,
    file_size: response.file_size
  }
  formattedFile.value = null
  ElMessage.success('原文档上传成功！请选择格式化规则后开始格式化。')
}

// 上传失败
const handleUploadError = () => {
  ElMessage.error('文件上传失败，请重试！')
}

// 开始格式化
const startFormat = async () => {
  if (!originalFile.value) {
    ElMessage.warning('请先上传文档！')
    return
  }
  
  isProcessing.value = true
  progress.value = 0
  
  try {
    // 调用格式化 API
    const response = await axios.post(
      `/api/format/${originalFile.value.file_id}`,
      formatRules
    )
    
    // 轮询任务状态
    const taskId = response.data.task_id
    pollTaskStatus(taskId)
    
  } catch (error) {
    isProcessing.value = false
    ElMessage.error('格式化启动失败：' + error.message)
  }
}

// 轮询任务状态
const pollTaskStatus = async (taskId) => {
  const poll = async () => {
    try {
      const response = await axios.get(`/api/task/${taskId}`)
      const task = response.data
      
      progress.value = task.progress
      
      if (task.status === 'completed') {
        isProcessing.value = false
        formattedFile.value = {
          file_id: task.output_file_id,
          filename: `格式化文档_${task.output_file_id}.docx`,
          file_size: 0
        }
        ElMessage.success('格式化完成！原文档未受影响。')
        return
      }
      
      if (task.status === 'failed') {
        isProcessing.value = false
        ElMessage.error('格式化失败：' + task.error_message)
        return
      }
      
      // 继续轮询
      setTimeout(poll, 1000)
      
    } catch (error) {
      isProcessing.value = false
      ElMessage.error('查询任务状态失败：' + error.message)
    }
  }
  
  poll()
}

// 下载原文档
const downloadOriginal = () => {
  window.open(`/api/download/original/${originalFile.value.file_id}`)
}

// 下载格式化文档
const downloadFormatted = () => {
  window.open(`/api/download/formatted/${formattedFile.value.file_id}`)
}

// 重置
const reset = () => {
  originalFile.value = null
  formattedFile.value = null
  isProcessing.value = false
  progress.value = 0
}

// 格式化文件大小
const formatFileSize = (bytes) => {
  if (!bytes) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}
</script>

<style scoped>
.document-compare-container {
  padding: 20px;
}

.upload-section {
  margin-bottom: 30px;
}

.preview-container {
  display: flex;
  gap: 20px;
  margin-bottom: 30px;
}

.preview-panel {
  flex: 1;
  border: 1px solid #dcdfe6;
  border-radius: 8px;
  padding: 20px;
  background: #fff;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  padding-bottom: 10px;
  border-bottom: 1px solid #ebeef5;
}

.panel-title {
  font-size: 16px;
  font-weight: bold;
}

.preview-area {
  min-height: 200px;
  padding: 15px;
  background: #f5f7fa;
  border-radius: 4px;
}

.file-info {
  margin: 5px 0;
  color: #606266;
}

.file-path {
  font-size: 12px;
  color: #909399;
  word-break: break-all;
}

.panel-actions {
  margin-top: 15px;
  text-align: center;
}

.format-rules-section {
  border: 1px solid #dcdfe6;
  border-radius: 8px;
  padding: 20px;
}

.action-buttons {
  margin-top: 20px;
  text-align: center;
}

.processing-text,
.placeholder-text {
  text-align: center;
  color: #909399;
  margin-top: 20px;
}
</style>
