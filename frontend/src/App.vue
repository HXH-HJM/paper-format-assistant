<template>
  <div class="app-container">
    <!-- 头部 -->
    <header class="app-header">
      <div class="header-inner">
        <h1>📚 论文格式助手</h1>
        <p class="subtitle">智能格式化 · 原文档安全保护</p>
      </div>
    </header>

    <!-- 主内容区 -->
    <main class="app-main">
      <el-row :gutter="16">

        <!-- 左侧配置栏 -->
        <el-col :span="7">
          <!-- 上传卡片 -->
          <el-card class="side-card" shadow="never">
            <template #header>
              <div class="card-header">
                <span>📤 上传文档</span>
                <el-tag type="success" size="small" effect="plain">原文档保护</el-tag>
              </div>
            </template>

            <el-upload
              class="upload-area"
              drag
              :action="UPLOAD_URL"
              :headers="uploadHeaders"
              :before-upload="handleBeforeUpload"
              :on-success="handleUploadSuccess"
              :on-error="handleUploadError"
              :show-file-list="false"
              accept=".docx"
              :disabled="isProcessing"
            >
              <el-icon class="upload-icon"><upload-filled /></el-icon>
              <div class="upload-text">
                拖拽 <strong>.docx</strong> 文件到此处<br />
                <em>或点击选择文件</em>
              </div>
            </el-upload>

            <!-- 原文档信息 -->
            <transition name="fade">
              <div v-if="originalDocument" class="doc-info-box">
                <el-icon color="#67c23a" :size="18"><circle-check-filled /></el-icon>
                <div class="doc-info-text">
                  <div class="doc-name" :title="originalDocument.original_filename">
                    {{ originalDocument.original_filename }}
                  </div>
                  <div class="doc-meta">
                    {{ formatSize(originalDocument.file_size) }} &nbsp;·&nbsp; 原文档已安全保存
                  </div>
                </div>
              </div>
            </transition>
          </el-card>

          <!-- 格式化规则卡片 -->
          <el-card v-if="originalDocument" class="side-card" shadow="never" style="margin-top:12px">
            <template #header>
              <div class="card-header">
                <span>⚙️ 格式规则</span>
                <el-tooltip content="以下规则用于格式化文档，不影响原文件" placement="top">
                  <el-icon color="#909399" style="cursor:pointer"><info-filled /></el-icon>
                </el-tooltip>
              </div>
            </template>

            <el-form :model="formatRules" label-width="80px" label-position="left" size="small">
              <!-- 字体设置 -->
              <el-divider content-position="left">正文字体</el-divider>

              <el-form-item label="字体">
                <el-select v-model="formatRules.font.font_name" style="width:100%">
                  <el-option label="宋体" value="宋体" />
                  <el-option label="仿宋" value="仿宋" />
                  <el-option label="楷体" value="楷体" />
                  <el-option label="微软雅黑" value="微软雅黑" />
                  <el-option label="Times New Roman" value="Times New Roman" />
                </el-select>
              </el-form-item>

              <el-form-item label="字号(磅)">
                <el-input-number
                  v-model="formatRules.font.font_size"
                  :min="8" :max="72" :step="0.5"
                  style="width:100%"
                />
              </el-form-item>

              <el-form-item label="加粗">
                <el-switch v-model="formatRules.font.is_bold" />
              </el-form-item>

              <!-- 段落设置 -->
              <el-divider content-position="left">段落</el-divider>

              <el-form-item label="行距倍数">
                <el-input-number
                  v-model="formatRules.paragraph.line_spacing"
                  :min="1" :max="5" :step="0.25"
                  style="width:100%"
                />
              </el-form-item>

              <el-form-item label="首行缩进">
                <el-input-number
                  v-model="formatRules.paragraph.first_line_indent"
                  :min="0" :max="8" :step="0.5"
                  style="width:100%"
                />
                <span class="unit-label">字符</span>
              </el-form-item>

              <el-form-item label="对齐">
                <el-select v-model="formatRules.paragraph.alignment" style="width:100%">
                  <el-option label="两端对齐" value="justify" />
                  <el-option label="左对齐" value="left" />
                  <el-option label="居中" value="center" />
                  <el-option label="右对齐" value="right" />
                </el-select>
              </el-form-item>

              <!-- 页面设置 -->
              <el-divider content-position="left">页面</el-divider>

              <el-form-item label="纸张">
                <el-select v-model="formatRules.paper_size" style="width:100%">
                  <el-option label="A4" value="A4" />
                  <el-option label="Letter" value="Letter" />
                </el-select>
              </el-form-item>

              <el-form-item label="页边距">
                <div class="margin-grid">
                  <div v-for="(key, label) in marginFields" :key="key" class="margin-item">
                    <el-input-number
                      v-model="formatRules[key]"
                      :min="0.5" :max="8" :step="0.1"
                      :controls="false"
                      size="small"
                    />
                    <span class="margin-label">{{ label }}</span>
                  </div>
                </div>
                <span class="unit-label">cm</span>
              </el-form-item>

              <!-- 标题设置 -->
              <el-divider content-position="left">标题层级</el-divider>

              <div
                v-for="(heading, idx) in formatRules.headings"
                :key="idx"
                class="heading-row"
              >
                <span class="heading-level-tag">H{{ heading.level }}</span>
                <el-select
                  v-model="heading.font_name"
                  placeholder="字体"
                  size="small"
                  style="width:90px"
                >
                  <el-option label="黑体" value="黑体" />
                  <el-option label="宋体" value="宋体" />
                  <el-option label="微软雅黑" value="微软雅黑" />
                  <el-option label="Times New Roman" value="Times New Roman" />
                </el-select>
                <el-input-number
                  v-model="heading.font_size"
                  :min="8" :max="36" :step="1"
                  size="small"
                  style="width:70px"
                  :controls="false"
                />
                <span class="unit-label" style="font-size:11px">磅</span>
                <el-select
                  v-model="heading.alignment"
                  size="small"
                  style="width:75px"
                >
                  <el-option label="居中" value="center" />
                  <el-option label="左对齐" value="left" />
                </el-select>
                <el-switch v-model="heading.is_bold" size="small" active-text="粗" />
              </div>
            </el-form>

            <!-- 操作按钮 -->
            <div class="action-bar">
              <el-button
                type="primary"
                size="default"
                :loading="isProcessing"
                @click="startFormat"
                style="width:100%"
              >
                <el-icon v-if="!isProcessing"><magic-stick /></el-icon>
                {{ isProcessing ? '格式化中…' : '🚀 开始格式化' }}
              </el-button>
              <el-button size="small" plain @click="reset" style="width:100%;margin-top:8px">
                重置
              </el-button>
            </div>
          </el-card>
        </el-col>

        <!-- 右侧预览区 -->
        <el-col :span="17">
          <el-row :gutter="12">

            <!-- 原文档预览 -->
            <el-col :span="12">
              <el-card shadow="never" class="preview-card">
                <template #header>
                  <div class="card-header">
                    <span>📄 原文档</span>
                    <el-tag type="info" size="small" effect="plain">只读 · 未修改</el-tag>
                  </div>
                </template>

                <div v-if="originalDocument" class="preview-wrap" ref="originalPreviewRef">
                  <!-- docx-preview 渲染容器 -->
                  <div v-if="originalPreviewLoading" class="preview-loading">
                    <el-icon class="spin"><loading /></el-icon> 加载预览中…
                  </div>
                  <div v-else ref="originalDocxContainer" class="docx-container"></div>
                </div>
                <div v-else class="preview-empty">
                  <el-empty description="请上传文档" :image-size="80" />
                </div>
              </el-card>
            </el-col>

            <!-- 格式化后预览 -->
            <el-col :span="12">
              <el-card shadow="never" class="preview-card">
                <template #header>
                  <div class="card-header">
                    <span>✨ 格式化结果</span>
                    <el-tag v-if="formattedDocument" type="success" size="small" effect="plain">新文件</el-tag>
                    <el-tag v-else-if="isProcessing" type="warning" size="small" effect="plain">处理中</el-tag>
                    <el-tag v-else type="info" size="small" effect="plain">待生成</el-tag>
                  </div>
                </template>

                <div v-if="isProcessing" class="preview-processing">
                  <el-progress
                    type="circle"
                    :percentage="progress"
                    :stroke-width="8"
                    :width="80"
                    status="success"
                  />
                  <p style="margin-top:12px;color:#606266">正在格式化…</p>
                  <p class="protect-note">✅ 原文档保持不变</p>
                </div>
                <div v-else-if="formattedDocument" class="preview-wrap">
                  <div v-if="formattedPreviewLoading" class="preview-loading">
                    <el-icon class="spin"><loading /></el-icon> 加载预览中…
                  </div>
                  <div v-else ref="formattedDocxContainer" class="docx-container"></div>
                </div>
                <div v-else class="preview-empty">
                  <el-empty description="格式化后显示在这里" :image-size="80" />
                </div>
              </el-card>
            </el-col>
          </el-row>

          <!-- 完成提示栏 -->
          <transition name="slide-down">
            <el-card v-if="formattedDocument && !isProcessing" shadow="never" class="result-bar">
              <div class="result-bar-inner">
                <div class="result-info">
                  <el-icon color="#67c23a" :size="20"><circle-check-filled /></el-icon>
                  <span>格式化完成！原文档 <strong>未受任何影响</strong>，已生成新文件。</span>
                </div>
                <div class="result-actions">
                  <el-button type="success" @click="downloadFormatted">
                    <el-icon><download /></el-icon> 下载格式化文档
                  </el-button>
                  <el-button plain @click="downloadOriginal">
                    <el-icon><document /></el-icon> 下载原文档
                  </el-button>
                </div>
              </div>
            </el-card>
          </transition>
        </el-col>

      </el-row>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, nextTick, onMounted } from 'vue'
import { ElMessage, ElNotification } from 'element-plus'
import axios from 'axios'
import {
  UploadFilled, Download, MagicStick,
  CircleCheckFilled, InfoFilled, Loading, Document
} from '@element-plus/icons-vue'

// ─── 配置 ──────────────────────────────────────────
const API_BASE = '/api'
const UPLOAD_URL = `${API_BASE}/upload`
const uploadHeaders = {}

// 页边距字段映射
const marginFields: Record<string, string> = {
  margin_top: '上',
  margin_bottom: '下',
  margin_left: '左',
  margin_right: '右'
}

// ─── 状态 ──────────────────────────────────────────
const originalDocument   = ref<any>(null)
const formattedDocument  = ref<any>(null)
const isProcessing       = ref(false)
const progress           = ref(0)

const originalPreviewLoading  = ref(false)
const formattedPreviewLoading = ref(false)

const originalDocxContainer  = ref<HTMLElement | null>(null)
const formattedDocxContainer = ref<HTMLElement | null>(null)

// ─── 格式化规则 ────────────────────────────────────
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
    alignment: 'justify'
  },
  paper_size: 'A4',
  margin_top: 2.54,
  margin_bottom: 2.54,
  margin_left: 3.17,
  margin_right: 3.17,
  headings: [
    { level: 1, font_name: '黑体', font_size: 16, is_bold: true, alignment: 'center', space_before: 24, space_after: 12 },
    { level: 2, font_name: '黑体', font_size: 14, is_bold: true, alignment: 'left',   space_before: 18, space_after: 9  },
    { level: 3, font_name: '黑体', font_size: 12, is_bold: true, alignment: 'left',   space_before: 12, space_after: 6  },
  ]
})

// ─── 上传处理 ──────────────────────────────────────
const handleBeforeUpload = (file: File) => {
  if (!file.name.toLowerCase().endsWith('.docx')) {
    ElMessage.error('仅支持 .docx 格式文件')
    return false
  }
  if (file.size / 1024 / 1024 > 50) {
    ElMessage.error('文件大小不能超过 50MB')
    return false
  }
  return true
}

const handleUploadSuccess = async (response: any) => {
  originalDocument.value = response
  formattedDocument.value = null

  ElMessage.success('原文档上传成功！')

  // 渲染原文档预览
  await nextTick()
  await renderPreview('original', response.file_id)
}

const handleUploadError = () => {
  ElMessage.error('上传失败，请检查后端服务是否启动')
}

// ─── 预览渲染（使用 docx-preview 库）─────────────────
const renderPreview = async (type: 'original' | 'formatted', fileId: string) => {
  const isOriginal = type === 'original'
  const loadingRef = isOriginal ? originalPreviewLoading : formattedPreviewLoading

  loadingRef.value = true

  try {
    // 获取 docx 文件流
    const res = await axios.get(`${API_BASE}/preview/${type}/${fileId}`, {
      responseType: 'arraybuffer'
    })

    const blob = new Blob([res.data], {
      type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    })

    // 等待 DOM 更新后获取容器
    await nextTick()
    const container = isOriginal ? originalDocxContainer.value : formattedDocxContainer.value
    if (!container) return

    // 动态导入 docx-preview（避免 SSR 问题）
    const { renderAsync } = await import('docx-preview')
    container.innerHTML = ''
    await renderAsync(blob, container, undefined, {
      className: 'docx-render',
      inWrapper: true,
      ignoreWidth: false,
      ignoreHeight: true,
      ignoreFonts: false,
      breakPages: true,
      useBase64URL: true,
    })
  } catch (err: any) {
    console.error('预览渲染失败', err)
    const container = isOriginal ? originalDocxContainer.value : formattedDocxContainer.value
    if (container) {
      container.innerHTML = '<div style="padding:20px;color:#f56c6c;">预览加载失败，请检查文档格式</div>'
    }
  } finally {
    loadingRef.value = false
  }
}

// ─── 格式化流程 ────────────────────────────────────
const startFormat = async () => {
  if (!originalDocument.value) {
    ElMessage.warning('请先上传文档！')
    return
  }

  isProcessing.value = true
  progress.value = 0
  formattedDocument.value = null

  try {
    const res = await axios.post(
      `${API_BASE}/format/${originalDocument.value.file_id}`,
      formatRules
    )

    // 异步轮询任务状态
    await pollTaskStatus(res.data.task_id)
  } catch (err: any) {
    isProcessing.value = false
    ElMessage.error('格式化启动失败：' + (err.response?.data?.detail || err.message || '未知错误'))
  }
}

const pollTaskStatus = async (taskId: string) => {
  const poll = async () => {
    try {
      const res = await axios.get(`${API_BASE}/task/${taskId}`)
      const task = res.data

      progress.value = task.progress || 0

      if (task.status === 'completed') {
        isProcessing.value = false
        formattedDocument.value = {
          file_id: task.output_file_id,
          filename: `格式化文档_${task.output_file_id}.docx`
        }

        await nextTick()
        await renderPreview('formatted', task.output_file_id)

        ElNotification({
          title: '格式化完成',
          message: '原文档未受任何影响，新文件已生成',
          type: 'success',
          duration: 4000
        })
        return
      }

      if (task.status === 'failed') {
        isProcessing.value = false
        ElMessage.error('格式化失败：' + (task.error_message || '未知错误'))
        return
      }

      // 仍在处理中，500ms 后再查
      setTimeout(poll, 500)
    } catch (err) {
      isProcessing.value = false
      ElMessage.error('查询任务状态失败')
    }
  }

  poll()
}

// ─── 下载 ──────────────────────────────────────────
const downloadOriginal = () => {
  window.open(`${API_BASE}/download/original/${originalDocument.value.file_id}`)
}

const downloadFormatted = () => {
  window.open(`${API_BASE}/download/formatted/${formattedDocument.value.file_id}`)
}

// ─── 重置 ──────────────────────────────────────────
const reset = () => {
  originalDocument.value  = null
  formattedDocument.value = null
  isProcessing.value      = false
  progress.value          = 0
}

// ─── 工具函数 ──────────────────────────────────────
const formatSize = (bytes: number) => {
  if (!bytes) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}
</script>

<style scoped>
/* ─── 整体布局 ─── */
.app-container {
  min-height: 100vh;
  background: #f0f2f5;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
  padding: 20px 32px;
  color: white;
}

.header-inner { max-width: 1600px; margin: 0 auto; }

.app-header h1 {
  margin: 0;
  font-size: 1.8rem;
  font-weight: 700;
}

.subtitle {
  margin: 4px 0 0;
  font-size: 0.95rem;
  opacity: 0.85;
}

.app-main {
  flex: 1;
  max-width: 1600px;
  width: 100%;
  margin: 0 auto;
  padding: 20px 24px;
  box-sizing: border-box;
}

/* ─── 卡片 ─── */
.side-card :deep(.el-card__body) { padding: 14px; }
.preview-card :deep(.el-card__body) { padding: 10px; }

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  font-size: 14px;
}

/* ─── 上传区 ─── */
.upload-area :deep(.el-upload-dragger) {
  padding: 24px 20px;
  border-radius: 10px;
}

.upload-icon {
  font-size: 36px;
  color: #c0c4cc;
  margin-bottom: 8px;
}

.upload-text {
  font-size: 13px;
  color: #606266;
  line-height: 1.6;
}

.upload-text em {
  color: #409eff;
  font-style: normal;
}

/* ─── 文档信息 ─── */
.doc-info-box {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin-top: 12px;
  padding: 10px 12px;
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
  border-radius: 8px;
}

.doc-info-text { flex: 1; min-width: 0; }

.doc-name {
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  color: #15803d;
}

.doc-meta {
  font-size: 11px;
  color: #6b7280;
  margin-top: 2px;
}

/* ─── 标题行 ─── */
.heading-row {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
  flex-wrap: wrap;
}

.heading-level-tag {
  font-size: 12px;
  font-weight: 700;
  color: #fff;
  background: #6366f1;
  border-radius: 4px;
  padding: 2px 6px;
  min-width: 24px;
  text-align: center;
}

/* ─── 页边距网格 ─── */
.margin-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
  margin-bottom: 4px;
}

.margin-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.margin-label {
  font-size: 11px;
  color: #909399;
}

.unit-label {
  font-size: 11px;
  color: #909399;
  margin-left: 4px;
}

/* ─── 操作按钮 ─── */
.action-bar {
  margin-top: 16px;
}

/* ─── 预览区 ─── */
.preview-card { margin-bottom: 12px; }

.preview-wrap {
  height: 520px;
  overflow: auto;
  background: #fafafa;
  border-radius: 6px;
}

.preview-empty,
.preview-processing {
  height: 480px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #909399;
}

.preview-loading {
  padding: 30px;
  text-align: center;
  color: #909399;
  font-size: 13px;
}

.protect-note {
  font-size: 12px;
  color: #67c23a;
  font-weight: 600;
}

/* docx-preview 渲染 */
.docx-container {
  padding: 4px;
}

:deep(.docx-render) {
  font-size: 13px !important;
}

:deep(.docx-wrapper) {
  background: transparent !important;
  padding: 0 !important;
}

:deep(.docx-wrapper > section.docx) {
  box-shadow: 0 1px 4px rgba(0,0,0,.12);
  margin-bottom: 8px !important;
}

/* 旋转动画 */
.spin {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to   { transform: rotate(360deg); }
}

/* ─── 结果提示栏 ─── */
.result-bar {
  margin-top: 12px;
}

.result-bar-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}

.result-info {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #374151;
}

.result-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

/* ─── 动画 ─── */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.4s ease;
}

.slide-down-enter-from,
.slide-down-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* ─── 表单微调 ─── */
:deep(.el-form-item) {
  margin-bottom: 10px;
}

:deep(.el-divider--horizontal) {
  margin: 10px 0 8px;
}

:deep(.el-divider__text) {
  font-size: 12px;
  color: #6b7280;
  font-weight: 600;
}
</style>
