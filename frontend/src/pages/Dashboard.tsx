import { Card, Row, Col, Statistic } from 'antd'
import { 
  VideoCameraOutlined, 
  GlobalOutlined, 
  ClockCircleOutlined,
  ArrowRightOutlined 
} from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { api } from '../services/api'

export default function Dashboard() {
  const navigate = useNavigate()
  const [stats, setStats] = useState({
    totalVideos: 0,
    totalDuration: 0,
    processingCount: 0,
  })

  useEffect(() => {
    // 加载统计数据
    loadStats()
  }, [])

  const loadStats = async () => {
    try {
      const [videosRes, usageRes] = await Promise.all([
        api.get('/videos?page=1&page_size=1'),
        api.get('/user/usage'),
      ])
      
      setStats({
        totalVideos: videosRes.total || 0,
        totalDuration: usageRes.total_duration_seconds || 0,
        processingCount: 0, // TODO: 实际查询处理中的数量
      })
    } catch (error) {
      console.error('加载统计失败:', error)
    }
  }

  return (
    <div>
      <h2 style={{ marginBottom: 24 }}>控制台</h2>

      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="总视频数"
              value={stats.totalVideos}
              prefix={<VideoCameraOutlined />}
              onClick={() => navigate('/videos')}
              style={{ cursor: 'pointer' }}
            />
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="处理中"
              value={stats.processingCount}
              prefix={<ClockCircleOutlined />}
              valueStyle={{ color: '#faad14' }}
            />
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="累计处理时长"
              value={Math.round(stats.totalDuration / 60)}
              suffix="分钟"
              prefix={<GlobalOutlined />}
            />
          </Card>
        </Col>

        <Col xs={24} sm={12} lg={6}>
          <Card 
            hoverable
            onClick={() => navigate('/upload')}
            style={{ height: '100%' }}
          >
            <div style={{ 
              display: 'flex', 
              alignItems: 'center', 
              justifyContent: 'center',
              height: '100%',
              flexDirection: 'column',
              gap: 8,
            }}>
              <span style={{ fontSize: 16, color: '#1890ff' }}>
                <VideoCameraOutlined /> 上传视频
              </span>
              <ArrowRightOutlined />
            </div>
          </Card>
        </Col>
      </Row>

      <Card title="快速开始" style={{ marginTop: 24 }}>
        <ol style={{ paddingLeft: 20, lineHeight: 2 }}>
          <li>点击「上传视频」按钮，选择要处理的短剧视频文件</li>
          <li>选择目标语种（支持 30+ 语种）</li>
          <li>选择合适的 AI 声优音色</li>
          <li>点击「开始处理」，等待系统自动完成翻译和配音</li>
          <li>处理完成后下载多语种版本视频</li>
        </ol>
      </Card>

      <Card title="支持语种" style={{ marginTop: 24 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
          {['英语', '西班牙语', '葡萄牙语', '法语', '德语', '俄语', 
            '日语', '韩语', '泰语', '越南语', '阿拉伯语', '土耳其语',
            '印尼语', '马来语', '印地语'].map(lang => (
            <span 
              key={lang}
              style={{
                padding: '4px 12px',
                background: '#f0f2f5',
                borderRadius: 4,
                fontSize: 14,
              }}
            >
              {lang}
            </span>
          ))}
        </div>
      </Card>
    </div>
  )
}
