import { useState } from 'react'
import { Card, Upload, Button, message, Progress, Select, Form } from 'antd'
import { UploadOutlined, InboxOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { api } from '../services/api'

const { Dragger } = Upload

export default function VideoUpload() {
  const navigate = useNavigate()
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [selectedFile, setSelectedFile] = useState<any>(null)
  const [form] = Form.useForm()

  const uploadProps = {
    name: 'file',
    multiple: false,
    accept: '.mp4,.mov,.avi,.mkv',
    maxCount: 1,
    beforeUpload: (file: File) => {
      // 检查文件大小（最大 2GB）
      const isLt2G = file.size / 1024 / 1024 / 1024 < 2
      if (!isLt2G) {
        message.error('视频大小不能超过 2GB!')
        return false
      }
      setSelectedFile(file)
      return false // 阻止自动上传
    },
    onRemove: () => {
      setSelectedFile(null)
    },
  }

  const handleUpload = async () => {
    if (!selectedFile) {
      message.error('请先选择视频文件')
      return
    }

    const values = await form.validateFields()
    
    setUploading(true)
    setProgress(0)

    try {
      // 上传视频
      const formData = new FormData()
      formData.append('file', selectedFile)

      const uploadRes = await api.post('/videos/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (progressEvent: any) => {
          const percentCompleted = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          )
          setProgress(percentCompleted)
        },
      })

      message.success('视频上传成功！')

      // 开始处理
      const processRes = await api.post(`/videos/${uploadRes.id}/process`, {
        target_languages: values.languages,
        voice_id: values.voice,
      })

      message.success('处理任务已创建，请在视频列表中查看进度')
      navigate('/videos')
    } catch (error: any) {
      message.error(error.response?.data?.detail || '操作失败')
    } finally {
      setUploading(false)
      setProgress(0)
      setSelectedFile(null)
      form.resetFields()
    }
  }

  return (
    <div>
      <h2 style={{ marginBottom: 24 }}>上传视频</h2>

      <Card>
        <Form form={form} layout="vertical">
          <Form.Item
            label="选择视频文件"
            rules={[{ required: true, message: '请上传视频文件' }]}
          >
            <Dragger {...uploadProps}>
              <p className="ant-upload-drag-icon">
                <InboxOutlined />
              </p>
              <p className="ant-upload-text">点击或拖拽文件到此区域上传</p>
              <p className="ant-upload-hint">
                支持 MP4、MOV、AVI、MKV 格式，单个文件最大 2GB
              </p>
            </Dragger>
          </Form.Item>

          <Form.Item
            name="languages"
            label="目标语种"
            rules={[{ required: true, message: '请选择目标语种' }]}
          >
            <Select
              mode="multiple"
              placeholder="选择要翻译的语种"
              options={[
                { value: 'en', label: '英语' },
                { value: 'es', label: '西班牙语' },
                { value: 'pt', label: '葡萄牙语' },
                { value: 'fr', label: '法语' },
                { value: 'de', label: '德语' },
                { value: 'ru', label: '俄语' },
                { value: 'ja', label: '日语' },
                { value: 'ko', label: '韩语' },
                { value: 'th', label: '泰语' },
                { value: 'vi', label: '越南语' },
                { value: 'ar', label: '阿拉伯语' },
              ]}
            />
          </Form.Item>

          <Form.Item
            name="voice"
            label="AI 声优"
            rules={[{ required: true, message: '请选择 AI 声优' }]}
          >
            <Select
              placeholder="选择配音音色"
              options={[
                { value: 'zh-CN-XiaoxiaoNeural', label: '晓晓 (女声 - 温柔)' },
                { value: 'zh-CN-YunxiNeural', label: '云希 (男声 - 沉稳)' },
                { value: 'en-US-JennyNeural', label: 'Jenny (女声 - 友好)' },
                { value: 'en-US-GuyNeural', label: 'Guy (男声 - 专业)' },
                { value: 'ja-JP-NanamiNeural', label: '七海 (女声 - 温柔)' },
                { value: 'ko-KR-SunHiNeural', label: 'SunHi (女声 - 明亮)' },
              ]}
            />
          </Form.Item>

          <Form.Item>
            <Button
              type="primary"
              onClick={handleUpload}
              loading={uploading}
              icon={<UploadOutlined />}
              size="large"
            >
              开始处理
            </Button>
          </Form.Item>
        </Form>

        {uploading && (
          <div style={{ marginTop: 16 }}>
            <Progress percent={progress} status="active" />
          </div>
        )}
      </Card>
    </div>
  )
}
