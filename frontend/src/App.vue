<template>
  <div class="app-container">
    <!-- 头部 -->
    <header class="app-header">
      <h1>📚 论文格式助手</h1>
      <p class="subtitle">智能格式化，原文档安全保护</p>
    </header>

    <!-- 主内容区 -->
    <main class="app-main">
      <el-row :gutter="20">
        <!-- 左侧：上传和规则配置 -->
        <el-col :span="8">
          <el-card class="upload-card">
            <template #header>
              <div class="card-header">
                <span>📤 上传文档</span>
                <el-tag type="success" size="small">原文档保护模式</el-tag>
              </div>
            </template>
            
            <!-- 上传组件 -->
            <el-upload
              class="upload-area"
              drag
              :action="UPLOAD_URL"
              :headers="uploadHeaders"
              :before-upload="handleBeforeUpload"
              :on-success="handleUploadSuccess"
              :on-error="handleUploadError"
              accept=".docx"
              :disabled="isProcessing"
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

            <!-- 原文档信息 -->
            <div v-if="originalDocument" class="document-info original">
              <el-alert
                title="原文档已安全保存"
                description="格式化操作不会影响您的原文档"
                type="success"
                :closable="false"
                show-icon
              />
              <div class="file-details">
                <p><strong>文件名：</strong>{{ originalDocument.filename }}</p>
                <p><strong>文件大小：</strong>{{ formatSize(originalDocument.file_size) }}</p>
                <p><strong>保存位置：</strong>uploads/ 目录</p>
              </div>
              <el-button type="primary" plain @click="downloadOriginal">
                <el-icon><Download /></el-icon> 下载原文档
              </el-button>
            </div>
          </el-card>

          <!-- 格式化规则 -->
          <el-card v-if="originalDocument" class="rules-card">
            <template #header>
              <div class="card-header">
                <span>⚙️ 格式化规则</span>
              </div>
            </template>
            
            <el-form :model="formatRules" label-width="100px" class="rules-form">
              <el-divider content-position="left">字体设置</el-divider>
              
              <el-form-item label="正文字体">
                <el-select v-model="formatRules.font.font_name" placeholder="选择字体">
                  <el-option label="宋体" value="宋体" />
                  <el-option label="Times New Roman" value="Times New Roman" />
                  <el-option label="微软雅黑" value="微软雅黑" />
                </el-select>
              </el-form-item>
              
              <el-form-item label="正文字号">
                <el-input-number v-model="formatRules.font.font_size" :min="8" :max="72" :step="0.5" />
                <span class="unit">磅</span>
              </el-form-item>
              
              <el-divider content-position="left">段落设置</el-divider>
              
              <el-form-item label="行距">
                <el-select v-model="lineSpacingType">
                  <el-option label="固定值" value="fixed" />
                  <el-option label="倍数" value="multiple" />
                </el-select>
              </el-form-item>
              
              <el-form-item label="行距值">
                <el-input-number v-model="formatRules.paragraph.line_spacing" :min="1" :max="3" :step="0.1" />
              </el-form-item>
              
              <el-form-item label="首行缩进">
                <el-input-number v-model="formatRules.paragraph.first_line_indent" :min="0" :max="10" :step="0.5" />
                <span class="unit">字符</span>
              </el-form-item>
              
              <el-divider content-position="left">页面设置</el-divider>
              
              <el-form-item label="纸张大小">
                <el-select v-model="formatRules.paper_size">
                  <el-option label="A4" value="A4" />
                  <el-option label="Letter" value="Letter" />
                </el-select>
              </el-form-item>
              
              <el-form-item label="页边距 (cm)">
                <el-row :gutter="10">
                  <el-col :span="6">
                    <el-input-number v-model="formatRules.margin_top" :min="0" :max="10" :step="0.1" size="small" />
                    <div class="margin-label">上</div>
                  </el-col>
                  <el-col :span="6">
                    <el-input-number v-model="formatRules.margin_bottom" :min="0" :max="10" :step="0.1" size="small" />
                    <div class="margin-label">下</div>
                  </el-col>
                  <el-col :span="6">
                    <el-input-number v-model="formatRules.margin_left" :min="0" :max="10" :step="0.1" size="small" />
                    <div class="margin-label">左</div>
                  </el-col>
                  <el-col :span="6">
                    <el-input-number v-model="formatRules.margin_right" :min="0" :max="10" :step="0.1" size="small" />
                    <div class="margin-label">右</div>
                  </el-col>
                </el-row>
              </el-form-item>
            </el-form>

            <div class="action-buttons">
              <el-button type="primary" size="large" @click="startFormat" :loading="isProcessing">
                <el-icon><MagicStick /></el-icon>
                {{ isProcessing ? '格式化中...' : '开始格式化' }}
              </el-button>
              <el-button size="large" @click="reset">重置</el-button>
            </div>
          </el-card>
        </el-col>

        <!-- 右侧：双预览区 -->
        <el-col :span="16">
          <el-row :gutter="20">
            <!-- 原文档预览 -->
            <el-col :span="12">
              <el-card class="preview-card">
                <template #header>
                  <div class="card-header">
                    <span>📄 原文档预览</span>
                    <el-tag type="info">原始版本</el-tag>
                  </div>
                </template>
                
                <div v-if="originalDocument" class="preview-area" ref="originalPreview">
                  <div v-html="originalPreviewHtml" class="docx-preview"></div>
                </div>
                <div v-else class="preview-placeholder">
                  <el-empty description="请上传文档" />
                </div>
              </el-card>
            </el-col>

            <!-- 格式化后预览 -->
            <el-col :span="12">
              <el-card class="preview-card">
                <template #header>
                  <div class="card-header">
                    <span>✨ 格式化后预览</span>
                    <el-tag v-if="formattedDocument" type="success">新文件</el-tag>
                    <el-tag v-else type="warning">待生成</el-tag>
                  </div>
                </template>
                
                <div v-if="formattedDocument" class="preview-area">
                  <div v-html="formattedPreviewHtml" class="docx-preview"></div>
                </div>
                <div v-else-if="isProcessing" class="preview-processing">
                  <el-progress :percentage="progress" status="success" :stroke-width="10" />
                  <p>正在格式化文档，请稍候...</p>
                  <p class="progress-note">原文档保持不变</p>
                </div>
                <div v-else class="preview-placeholder">
                  <el-empty description="格式化后显示在这里" />
                </div>
              </el-card>
            </el-col>
          </el-row>

          <!-- 格式化结果 -->
          <el-card v-if="formattedDocument" class="result-card">
            <template #header>
              <div class="card-header">
                <span>🎉 格式化完成</span>
              </div>
            </template>
            
            <el-alert
              title="原文档未受任何影响"
              description="格式化后的文档是新生成的文件，原文档仍保存在 uploads/ 目录中"
              type="success"
              :closable="false"
              show-icon
            />
            
            <div class="result-actions">
              <el-button type="success" size="large" @click="downloadFormatted">
                <el-icon><Download /></el-icon>
                下载格式化后的文档
              </el-button>
              <el-button size="large" @click="reset">
                处理新文档
              </el-button>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { UploadFilled, Download, MagicStick } from '@element-plus/icons-vue'

// API 配置
const API_BASE = '/api'
const UPLOAD_URL = `${API_BASE}/upload`

// 上传头
const uploadHeaders = {
  // 'Authorization': 'Bearer xxx'  // 如果需要认证
}

// 文档状态
const originalDocument = ref<any>(null)
const formattedDocument = ref<any>(null)
const isProcessing = ref(false)
const progress = ref(0)

// 预览 HTML
const originalPreviewHtml = ref('')
const formattedPreviewHtml = ref('')

// 行距类型
const lineSpacingType = ref('multiple')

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
const handleBeforeUpload = (file: File) => {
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
const handleUploadSuccess = async (response: any) => {
  originalDocument.value = response
  formattedDocument.value = null
  originalPreviewHtml.value = ''
  
  ElMessage.success('原文档上传成功！请选择格式化规则后开始格式化。')
  
  // 加载原文档预览
  await loadPreview(response.file_id, 'original')
}

// 上传失败
const handleUploadError = () => {
  ElMessage.error('文件上传失败，请重试！')
}

// 加载预览
const loadPreview = async (fileId: string, type: 'original' | 'formatted') => {
  try {
    // 获取文件内容用于预览
    const response = await axios.get(`${API_BASE}/preview/${type}/${fileId}`, {
      responseType: 'blob'
    })
    
    // 使用 docx-preview 渲染
    const docxPreview = await import('docx-preview')
    const blob = new Blob([response.data], { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' })
    
    const container = document.createElement('div')
    await docxPreview.default.renderAsync(blob, container)
    
    if (type === 'original') {
      originalPreviewHtml.value = container.innerHTML
    } else {
      formattedPreviewHtml.value = container.innerHTML
    }
  } catch (error) {
    console.error('预览加载失败:', error)
  }
}

// 开始格式化
const startFormat = async () => {
  if (!originalDocument.value) {
    ElMessage.warning('请先上传文档！')
    return
  }
  
  isProcessing.value = true
  progress.value = 0
  
  try {
    // 启动格式化任务
    const response = await axios.post(
      `${API_BASE}/format/${originalDocument.value.file_id}`,
      formatRules
    )
    
    const taskId = response.data.task_id
    
    // 轮询任务状态
    await pollTaskStatus(taskId)
    
  } catch (error: any) {
    isProcessing.value = false
    ElMessage.error('格式化启动失败：' + (error.message || '未知错误'))
  }
}

// 轮询任务状态
const pollTaskStatus = async (taskId: string) => {
  const poll = async () => {
    try {
      const response = await axios.get(`${API_BASE}/task/${taskId}`)
      const task = response.data
      
      progress.value = task.progress || 0
      
      if (task.status === 'completed') {
        isProcessing.value = false
        formattedDocument.value = {
          file_id: task.output_file_id,
          filename: `格式化文档_${task.output_file_id}.docx`
        }
        
        // 加载格式化后的预览
        await loadPreview(task.output_file_id, 'formatted')
        
        ElMessage.success('格式化完成！原文档未受影响。')
        return
      }
      
      if (task.status === 'failed') {
        isProcessing.value = false
        ElMessage.error('格式化失败：' + (task.error_message || '未知错误'))
        return
      }
      
      // 继续轮询
      setTimeout(poll, 1000)
      
    } catch (error) {
      isProcessing.value = false
      ElMessage.error('查询任务状态失败')
    }
  }
  
  poll()
}

// 下载原文档
const downloadOriginal = () => {
  window.open(`${API_BASE}/download/original/${originalDocument.value.file_id}`)
}

// 下载格式化文档
const downloadFormatted = () => {
  window.open(`${API_BASE}/download/formatted/${formattedDocument.value.file_id}`)
}

// 重置
const reset = () => {
  originalDocument.value = null
  formattedDocument.value = null
  isProcessing.value = false
  progress.value = 0
  originalPreviewHtml.value = ''
  formattedPreviewHtml.value = ''
}

// 格式化文件大小
const formatSize = (bytes: number) => {
  if (!bytes) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}
</script>

<style scoped>
.app-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.app-header {
  text-align: center;
  color: white;
  margin-bottom: 30px;
}

.app-header h1 {
  font-size: 2.5rem;
  margin-bottom: 10px;
}

.subtitle {
  font-size: 1.2rem;
  opacity: 0.9;
}

.app-main {
  max-width: 1600px;
  margin: 0 auto;
}

.upload-card,
.rules-card,
.preview-card,
.result-card {
  margin-bottom: 20px;
  border-radius: 12px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: bold;
}

.document-info {
  margin-top: 20px;
  padding: 15px;
  background: #f5f7fa;
  border-radius: 8px;
}

.file-details {
  margin: 15px 0;
}

.file-details p {
  margin: 8px 0;
  color: #606266;
}

.rules-form {
  margin-top: 10px;
}

.unit {
  margin-left: 8px;
  color: #909399;
}

.margin-label {
  text-align: center;
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.action-buttons {
  margin-top: 20px;
  text-align: center;
}

.preview-area {
  min-height: 400px;
  max-height: 500px;
  overflow: auto;
  background: #fafafa;
  border-radius: 4px;
  padding: 10px;
}

.docx-preview {
  font-size: 14px;
  line-height: 1.6;
}

.preview-placeholder,
.preview-processing {
  min-height: 400px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}

.preview-processing {
  color: #606266;
}

.progress-note {
  color: #67c23a;
  font-weight: bold;
  margin-top: 10px;
}

.result-actions {
  margin-top: 20px;
  text-align: center;
}

:deep(.el-card__header) {
  background: #f5f7fa;
}
</style>
