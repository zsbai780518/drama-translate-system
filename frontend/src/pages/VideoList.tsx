import { useState, useEffect } from 'react'
import { Table, Tag, Button, Space, Modal, message, Progress, Popover } from 'antd'
import { PlayCircleOutlined, DownloadOutlined, DeleteOutlined, ReloadOutlined } from '@ant-design/icons'
import { api } from '../services/api'
import dayjs from 'dayjs'

export default function VideoList() {
  const [videos, setVideos] = useState<any[]>([])
  const [loading, setLoading] = useState(false)
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(20)
  const [autoRefresh, setAutoRefresh] = useState(true)

  useEffect(() => {
    loadVideos()
    
    // 自动刷新（处理中的视频）
    const interval = setInterval(() => {
      if (autoRefresh) {
        loadVideos()
      }
    }, 5000)
    
    return () => clearInterval(interval)
  }, [page, pageSize, autoRefresh])

  const loadVideos = async () => {
    setLoading(true)
    try {
      const res = await api.get(`/videos?page=${page}&page_size=${pageSize}`)
      setVideos(res.items)
      setTotal(res.total)
    } catch (error) {
      message.error('加载视频列表失败')
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = (id: string) => {
    Modal.confirm({
      title: '确认删除',
      content: '确定要删除这个视频吗？此操作不可恢复。',
      onOk: async () => {
        try {
          await api.delete(`/videos/${id}`)
          message.success('删除成功')
          loadVideos()
        } catch (error) {
          message.error('删除失败')
        }
      },
    })
  }

  const columns = [
    {
      title: '视频名称',
      dataIndex: 'original_name',
      key: 'original_name',
      ellipsis: true,
    },
    {
      title: '时长',
      dataIndex: 'duration_seconds',
      key: 'duration_seconds',
      render: (duration: number) => duration ? `${Math.round(duration)}秒` : '-',
    },
    {
      title: '分辨率',
      key: 'resolution',
      render: (_: any, record: any) => 
        record.resolution_width && record.resolution_height 
          ? `${record.resolution_width}x${record.resolution_height}`
          : '-',
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string, record: any) => {
        const colorMap: Record<string, string> = {
          uploaded: 'default',
          processing: 'processing',
          completed: 'success',
          failed: 'error',
        }
        const statusMap: Record<string, string> = {
          uploaded: '已上传',
          processing: '处理中',
          completed: '已完成',
          failed: '失败',
        }
        
        // 处理中显示进度
        if (status === 'processing' && record.tasks && record.tasks.length > 0) {
          const avgProgress = Math.round(
            record.tasks.reduce((sum: number, t: any) => sum + (t.progress_percent || 0), 0) / record.tasks.length
          )
          return (
            <div style={{ width: 120 }}>
              <Tag color={colorMap[status]} style={{ marginBottom: 4 }}>{statusMap[status]}</Tag>
              <Progress percent={avgProgress} size="small" strokeColor="#1890ff" />
            </div>
          )
        }
        
        return <Tag color={colorMap[status]}>{statusMap[status]}</Tag>
      },
    },
    {
      title: '上传时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date: string) => dayjs(date).format('YYYY-MM-DD HH:mm'),
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: any) => (
        <Space>
          <Button 
            type="link" 
            icon={<PlayCircleOutlined />}
            disabled={record.status !== 'completed'}
          >
            预览
          </Button>
          <Button 
            type="link" 
            icon={<DownloadOutlined />}
            disabled={record.status !== 'completed'}
          >
            下载
          </Button>
          <Button 
            type="link"
            icon={<ReloadOutlined />}
            onClick={() => loadVideos()}
            title="刷新"
          />
          <Button 
            type="link" 
            danger
            icon={<DeleteOutlined />}
            onClick={() => handleDelete(record.id)}
          >
            删除
          </Button>
        </Space>
      ),
    },
  ]

  return (
    <div>
      <h2 style={{ marginBottom: 24 }}>视频列表</h2>

      <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between' }}>
        <div>
          <Button 
            type={autoRefresh ? 'primary' : 'default'} 
            size="small"
            onClick={() => setAutoRefresh(!autoRefresh)}
          >
            自动刷新：{autoRefresh ? '开' : '关'}
          </Button>
        </div>
      </div>

      <Table
        columns={columns}
        dataSource={videos}
        rowKey="id"
        loading={loading}
        pagination={{
          current: page,
          pageSize,
          total,
          showSizeChanger: true,
          showTotal: (total) => `共 ${total} 条`,
          onChange: (p, ps) => {
            setPage(p)
            setPageSize(ps)
          },
        }}
      />
    </div>
  )
}
