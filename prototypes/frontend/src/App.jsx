import { useState, useEffect, useCallback } from 'react'
import { api } from './api'

const emptyExpert = {
  name: '', organization: '', department: '', title: '', industry: '',
  research_domain: '', research_direction: '', social_positions: '', honors: '',
  data_supply_demand: '', annotation_willingness: '', onsite_willingness: '',
  risk_notes: '', expertise_summary: '', cooperation_points: '',
}

export default function App() {
  const [page, setPage] = useState('experts')
  const [experts, setExperts] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [industryFilter, setIndustryFilter] = useState([])
  const [orgFilter, setOrgFilter] = useState('')
  const [tags, setTags] = useState([])
  const [selectedExpert, setSelectedExpert] = useState(null)
  const [quality, setQuality] = useState(null)
  const [showAddExpert, setShowAddExpert] = useState(false)

  const loadExperts = useCallback(async () => {
    setLoading(true)
    try {
      const params = { limit: 500 }
      if (search) params.keyword = search
      if (industryFilter.length > 0) params.industry = industryFilter.join(',')
      if (orgFilter) params.organization = orgFilter
      const data = await api.listExperts(params)
      setExperts(data)
    } catch (e) {
      console.error(e)
    }
    setLoading(false)
  }, [search, industryFilter, orgFilter])

  useEffect(() => { loadExperts() }, [loadExperts])

  useEffect(() => {
    api.listTags().then(setTags).catch(() => {})
    api.dataQuality().then(setQuality).catch(() => {})
  }, [])

  const navItems = [
    { key: 'experts', label: '专家库' },
    { key: 'training', label: '硕博联培' },
    { key: 'tags', label: '标签管理' },
    { key: 'quality', label: '数据质量' },
  ]

  return (
    <div className="app">
      <aside className="sidebar">
        <h1>专家库系统</h1>
        <nav>
          {navItems.map(item => (
            <a key={item.key} href="#"
              className={page === item.key ? 'active' : ''}
              onClick={(e) => { e.preventDefault(); setPage(item.key) }}>
              {item.label}
            </a>
          ))}
        </nav>
      </aside>

      <main className="main">
        {page === 'experts' && (
          <ExpertPage
            experts={experts}
            loading={loading}
            search={search} setSearch={setSearch}
            industryFilter={industryFilter} setIndustryFilter={setIndustryFilter}
            orgFilter={orgFilter} setOrgFilter={setOrgFilter}
            onSelect={setSelectedExpert}
            onRefresh={loadExperts}
            onAddExpert={() => setShowAddExpert(true)}
          />
        )}
        {page === 'training' && <TrainingPage />}
        {page === 'tags' && <TagsPage tags={tags} setTags={setTags} />}
        {page === 'quality' && <QualityPage quality={quality} setQuality={setQuality} />}
      </main>

      {showAddExpert && (
        <AddExpertModal
          onClose={() => setShowAddExpert(false)}
          onSaved={() => { setShowAddExpert(false); loadExperts() }}
        />
      )}

      {selectedExpert && (
        <ExpertDetail
          expert={selectedExpert}
          onClose={() => setSelectedExpert(null)}
          onRefresh={() => { loadExperts(); setSelectedExpert(null) }}
        />
      )}
    </div>
  )
}

// ================================================================
// 专家库页面
// ================================================================
function ExpertPage({ experts, loading, search, setSearch, industryFilter, setIndustryFilter, orgFilter, setOrgFilter, onSelect, onRefresh, onAddExpert }) {
  // 预定义行业列表及人数
  const industryCounts = { '科学': 52, '制造': 31, '教育': 23, '文旅': 9, '医疗': 9, '具身': 8, '城市治理': 7, '自动驾驶': 7, '金融': 6, '交通': 3, '其他': 4 }
  const industries = Object.keys(industryCounts)

  // 提取所有单位（排序）
  const orgs = [...new Set(experts.map(e => e.organization).filter(Boolean))].sort()

  const toggleIndustry = (ind) => {
    if (industryFilter.includes(ind)) {
      setIndustryFilter(industryFilter.filter(i => i !== ind))
    } else {
      setIndustryFilter([...industryFilter, ind])
    }
  }

  const handleExport = () => {
    if (experts.length === 0) return
    // 表结构按台账要求设计
    const headers = [
      '单位性质', '行业（可多个）', '姓名', '学校/公司', '职称/职务', '学院/部门',
      '社会兼职', '人才称号与荣誉', '研究领域/所属行业', '研究方向/重点方向',
      '代表项目', '语料供给/语料需求', '可合作点', '标注能力', '风险点'
    ]
    const rows = experts.map(e => [
      e.classification,          // 单位性质
      e.field,                   // 行业（可多个）
      e.name,                    // 姓名
      e.organization,            // 学校/公司
      e.title,                   // 职称/职务
      e.department,              // 学院/部门
      e.social_positions,        // 社会兼职
      e.honors,                  // 人才称号与荣誉
      e.research_domain,         // 研究领域/所属行业
      e.research_direction,      // 研究方向/重点方向
      e.research_project,        // 代表项目
      e.data_supply_demand,      // 语料供给/语料需求
      e.cooperation_points,      // 可合作点
      e.annotation_willingness,  // 标注能力
      e.risk_notes,              // 风险点
    ])
    const csv = [headers, ...rows]
      .map(row => row.map(cell => `"${(cell || '').toString().replace(/"/g, '""').replace(/\r?\n/g, ' ')}"`).join(','))
      .join('\n')
    const blob = new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `专家库_${new Date().toISOString().slice(0, 10)}.csv`
    a.click()
    URL.revokeObjectURL(url)
  }

  const clearFilters = () => {
    setSearch('')
    setOrgFilter('')
    setIndustryFilter([])
  }

  return (
    <>
      <div className="page-header">
        <h2>专家库 ({experts.length} 人)</h2>
        <div className="page-header-actions">
          <button className="btn-primary" onClick={onAddExpert}>+ 新增专家</button>
          <button className="btn-secondary" onClick={handleExport} disabled={experts.length === 0}>导出 CSV</button>
        </div>
      </div>

      <div className="search-bar">
        <input placeholder="搜索姓名、单位、研究方向..." value={search} onChange={(e) => setSearch(e.target.value)} />
        <select value={orgFilter} onChange={(e) => setOrgFilter(e.target.value)}>
          <option value="">全部单位</option>
          {orgs.map(o => <option key={o} value={o}>{o}</option>)}
        </select>
        <div className="multi-select">
          <span className="multi-select-label">行业</span>
          <div className="multi-select-options">
            {industries.map(ind => (
              <button
                key={ind}
                className={`chip ${industryFilter.includes(ind) ? 'chip-active' : ''}`}
                onClick={() => toggleIndustry(ind)}
              >
                {ind} ({industryCounts[ind]})
              </button>
            ))}
          </div>
        </div>
        {(search || orgFilter || industryFilter.length > 0) && (
          <button className="btn-link" onClick={clearFilters}>清除筛选</button>
        )}
      </div>

      {loading ? (
        <div className="empty">加载中...</div>
      ) : experts.length === 0 ? (
        <div className="empty">暂无专家数据</div>
      ) : (
        <div className="expert-grid">
          {experts.map(expert => (
            <div key={expert.id} className="expert-card" onClick={() => onSelect(expert)}>
              <h3>{expert.name}</h3>
              <div className="org">
                {expert.classification && <span className="classification-tag">{expert.classification}</span>}
                {expert.organization || '单位未知'}
              </div>
              <div className="title">{expert.title || ''}</div>
              {expert.research_domain && <div className="domain">🏷 {expert.research_domain}</div>}
              {expert.cooperation_points && (
                <div style={{ fontSize: 12, color: '#52c41a', marginBottom: 8 }}>✓ {expert.cooperation_points}</div>
              )}
              <div className="tag-list">
                {expert.tags.map(tag => (
                  <span key={tag.id} className={`tag ${tag.category}`}>{tag.name}</span>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </>
  )
}

// ================================================================
// 新增专家弹窗
// ================================================================
function AddExpertModal({ onClose, onSaved }) {
  const [form, setForm] = useState(emptyExpert)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.name.trim()) { setError('姓名必填'); return }
    setSaving(true)
    setError('')
    try {
      const data = { ...form }
      Object.keys(data).forEach(k => { if (!data[k]) data[k] = undefined })
      data.data_source = '前端录入'
      await api.createExpert(data)
      onSaved()
    } catch (err) {
      setError('保存失败: ' + err.message)
    }
    setSaving(false)
  }

  const fields = [
    ['单位性质', 'classification', 'text'],
    ['姓名*', 'name', 'text'],
    ['学校/公司', 'organization', 'text'],
    ['学院/部门', 'department', 'text'],
    ['职称/职务', 'title', 'text'],
    ['行业', 'field', 'text'],
    ['研究领域', 'research_domain', 'text'],
    ['研究方向', 'research_direction', 'text'],
    ['社会兼职', 'social_positions', 'text'],
    ['人才称号', 'honors', 'text'],
    ['代表项目', 'research_project', 'text'],
    ['语料供给/需求', 'data_supply_demand', 'text'],
    ['可合作点', 'cooperation_points', 'text'],
    ['标注能力', 'annotation_willingness', 'text'],
    ['风险点', 'risk_notes', 'text'],
  ]

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()} style={{ maxWidth: 700 }}>
        <div className="modal-header">
          <h2>新增专家</h2>
          <button className="close-btn" onClick={onClose}>×</button>
        </div>
        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            {error && <div style={{ color: '#ff4d4f', marginBottom: 12, padding: 8, background: '#fff2f0', borderRadius: 4 }}>{error}</div>}
            <div className="info-grid">
              {fields.map(([label, key, type]) => (
                <div key={key} className="info-item">
                  <label>{label}</label>
                  <input type={type} value={form[key]} onChange={set(key)} placeholder={label.replace('*', '')} />
                </div>
              ))}
            </div>
          </div>
          <div style={{ padding: '16px 24px', borderTop: '1px solid #eee', display: 'flex', justifyContent: 'flex-end', gap: 8 }}>
            <button type="button" className="btn-secondary" onClick={onClose}>取消</button>
            <button type="submit" className="btn-primary" disabled={saving}>{saving ? '保存中...' : '保存'}</button>
          </div>
        </form>
      </div>
    </div>
  )
}

// ================================================================
// 专家详情（含编辑）
// ================================================================
function ExpertDetail({ expert, onClose, onRefresh }) {
  const [detail, setDetail] = useState(expert)
  const [communications, setCommunications] = useState([])
  const [outcomes, setOutcomes] = useState([])
  const [activeTab, setActiveTab] = useState('profile')
  const [showAddComm, setShowAddComm] = useState(false)
  const [editing, setEditing] = useState(false)
  const [editForm, setEditForm] = useState({})
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const loadDetail = useCallback(() => {
    api.getExpert(expert.id).then(setDetail)
    api.listCommunications(expert.id).then(setCommunications)
    api.listOutcomes(expert.id).then(setOutcomes)
  }, [expert.id])

  useEffect(() => { loadDetail() }, [loadDetail])

  const fields = [
    ['单位性质', 'classification', 'text'],
    ['姓名', 'name', 'text'],
    ['学校/公司', 'organization', 'text'],
    ['学院/部门', 'department', 'text'],
    ['职称/职务', 'title', 'text'],
    ['行业', 'field', 'text'],
    ['研究领域', 'research_domain', 'text'],
    ['研究方向', 'research_direction', 'textarea'],
    ['社会兼职', 'social_positions', 'textarea'],
    ['人才称号', 'honors', 'textarea'],
    ['代表项目', 'research_project', 'textarea'],
    ['语料供给/需求', 'data_supply_demand', 'textarea'],
    ['可合作点', 'cooperation_points', 'textarea'],
    ['标注能力', 'annotation_willingness', 'text'],
    ['风险点', 'risk_notes', 'textarea'],
  ]

  const startEdit = () => {
    const form = {}
    fields.forEach(([_, key]) => { form[key] = detail[key] || '' })
    setEditForm(form)
    setEditing(true)
    setError('')
  }

  const cancelEdit = () => {
    setEditing(false)
    setError('')
  }

  const saveEdit = async () => {
    if (!editForm.name?.trim()) {
      setError('姓名必填')
      return
    }
    setSaving(true)
    setError('')
    try {
      const data = { ...editForm }
      Object.keys(data).forEach(k => { if (!data[k]) data[k] = undefined })
      const updated = await api.updateExpert(expert.id, data)
      setDetail(updated)
      setEditing(false)
      onRefresh()
    } catch (err) {
      setError('保存失败: ' + err.message)
    }
    setSaving(false)
  }

  const setField = (key) => (e) => setEditForm({ ...editForm, [key]: e.target.value })

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div>
            <h2>{detail.name}</h2>
            <div style={{ color: '#666', marginTop: 4 }}>
              {detail.organization} {detail.title ? `· ${detail.title}` : ''}
            </div>
          </div>
          <button className="close-btn" onClick={onClose}>×</button>
        </div>

        <div className="modal-body">
          <div className="tag-list" style={{ marginBottom: 20 }}>
            {detail.tags.map(tag => (
              <span key={tag.id} className={`tag ${tag.category}`}>{tag.name}</span>
            ))}
          </div>

          <div style={{ display: 'flex', gap: 16, marginBottom: 20, borderBottom: '1px solid #eee' }}>
            {['profile', 'communications', 'outcomes'].map(tab => (
              <button key={tab} onClick={() => setActiveTab(tab)} className={activeTab === tab ? 'tab-active' : 'tab'}>
                {tab === 'profile' ? '基本信息' : tab === 'communications' ? `沟通记录(${communications.length})` : `成果(${outcomes.length})`}
              </button>
            ))}
          </div>

          {activeTab === 'profile' && (
            <div>
              {!editing ? (
                <div>
                  <div style={{ marginBottom: 16, textAlign: 'right' }}>
                    <button className="btn-primary" onClick={startEdit}>编辑</button>
                  </div>
                  <div className="info-grid">
                    {fields.map(([label, key]) => (
                      <div key={key} className="info-item">
                        <label>{label}</label>
                        <span>{detail[key] || '-'}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <div>
                  {error && <div style={{ color: '#ff4d4f', marginBottom: 12, padding: 8, background: '#fff2f0', borderRadius: 4 }}>{error}</div>}
                  <div className="info-grid">
                    {fields.map(([label, key, type]) => (
                      <div key={key} className="info-item">
                        <label>{label}</label>
                        {type === 'textarea' ? (
                          <textarea value={editForm[key]} onChange={setField(key)} rows={2} />
                        ) : (
                          <input type="text" value={editForm[key]} onChange={setField(key)} />
                        )}
                      </div>
                    ))}
                  </div>
                  <div style={{ marginTop: 16, display: 'flex', justifyContent: 'flex-end', gap: 8 }}>
                    <button className="btn-secondary" onClick={cancelEdit} disabled={saving}>取消</button>
                    <button className="btn-primary" onClick={saveEdit} disabled={saving}>{saving ? '保存中...' : '保存'}</button>
                  </div>
                </div>
              )}
            </div>
          )}

          {activeTab === 'communications' && (
            <div>
              <div style={{ marginBottom: 12, textAlign: 'right' }}>
                <button className="btn-primary" onClick={() => setShowAddComm(true)}>+ 添加沟通记录</button>
              </div>
              <div className="timeline">
                {communications.length === 0 && <div className="empty">暂无沟通记录</div>}
                {communications.map(c => (
                  <div key={c.id} className="timeline-item">
                    <div className="date">{c.occurred_at}</div>
                    <div className="type">{c.record_type}</div>
                    <div className="summary">{c.summary}</div>
                    {c.next_action && <div style={{ color: '#52c41a', marginTop: 4 }}>下一步: {c.next_action}</div>}
                  </div>
                ))}
              </div>
            </div>
          )}

          {activeTab === 'outcomes' && (
            <div>
              {outcomes.length === 0 && <div className="empty">暂无成果记录</div>}
              {outcomes.map(o => (
                <div key={o.id} style={{ padding: '12px 0', borderBottom: '1px solid #f0f0f0' }}>
                  <div style={{ fontWeight: 500 }}>{o.title}</div>
                  <div style={{ color: '#888', fontSize: 12, marginTop: 4 }}>
                    {o.outcome_type} {o.expert_role ? `· ${o.expert_role}` : ''} {o.occurred_date ? `· ${o.occurred_date}` : ''}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {showAddComm && (
        <AddCommunicationModal
          expertId={expert.id}
          onClose={() => setShowAddComm(false)}
          onSaved={() => { setShowAddComm(false); loadDetail() }}
        />
      )}
    </div>
  )
}

// ================================================================
// 添加沟通记录弹窗
// ================================================================
function AddCommunicationModal({ expertId, onClose, onSaved }) {
  const [form, setForm] = useState({
    record_type: 'meeting',
    occurred_at: new Date().toISOString().slice(0, 10),
    summary: '',
    next_action: '',
    related_project: '',
    owner: '',
  })
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.summary.trim()) { setError('沟通摘要必填'); return }
    setSaving(true)
    setError('')
    try {
      await api.createCommunication(expertId, form)
      onSaved()
    } catch (err) {
      setError('保存失败: ' + err.message)
    }
    setSaving(false)
  }

  const typeOptions = [
    ['meeting', '会议'], ['visit', '拜访'], ['survey', '调研'],
    ['call', '电话'], ['email', '邮件'], ['other', '其他'],
  ]

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()} style={{ maxWidth: 560 }}>
        <div className="modal-header">
          <h2>添加沟通记录</h2>
          <button className="close-btn" onClick={onClose}>×</button>
        </div>
        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            {error && <div style={{ color: '#ff4d4f', marginBottom: 12, padding: 8, background: '#fff2f0', borderRadius: 4 }}>{error}</div>}
            <div className="form-row">
              <label>沟通类型</label>
              <select value={form.record_type} onChange={set('record_type')}>
                {typeOptions.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </select>
            </div>
            <div className="form-row">
              <label>日期</label>
              <input type="date" value={form.occurred_at} onChange={set('occurred_at')} />
            </div>
            <div className="form-row">
              <label>沟通摘要*</label>
              <textarea value={form.summary} onChange={set('summary')} rows={4} placeholder="请输入沟通内容摘要" />
            </div>
            <div className="form-row">
              <label>下一步动作</label>
              <input type="text" value={form.next_action} onChange={set('next_action')} placeholder="下一步计划" />
            </div>
            <div className="form-row">
              <label>关联项目/活动</label>
              <input type="text" value={form.related_project} onChange={set('related_project')} placeholder="关联的项目或活动名称" />
            </div>
            <div className="form-row">
              <label>记录人</label>
              <input type="text" value={form.owner} onChange={set('owner')} placeholder="记录人姓名" />
            </div>
          </div>
          <div style={{ padding: '16px 24px', borderTop: '1px solid #eee', display: 'flex', justifyContent: 'flex-end', gap: 8 }}>
            <button type="button" className="btn-secondary" onClick={onClose}>取消</button>
            <button type="submit" className="btn-primary" disabled={saving}>{saving ? '保存中...' : '保存'}</button>
          </div>
        </form>
      </div>
    </div>
  )
}

// ================================================================
// 标签管理
// ================================================================
function TagsPage({ tags, setTags }) {
  const [showAdd, setShowAdd] = useState(false)
  const [editingTag, setEditingTag] = useState(null)
  const [form, setForm] = useState({ name: '', category: 'custom', description: '' })
  const [error, setError] = useState('')

  const loadTags = () => api.listTags().then(setTags).catch(() => {})
  useEffect(() => { loadTags() }, [])

  const startAdd = () => {
    setForm({ name: '', category: 'custom', description: '' })
    setEditingTag(null)
    setShowAdd(true)
    setError('')
  }

  const startEdit = (tag) => {
    setForm({ name: tag.name, category: tag.category, description: tag.description || '' })
    setEditingTag(tag)
    setShowAdd(true)
    setError('')
  }

  const save = async () => {
    if (!form.name.trim()) { setError('标签名必填'); return }
    try {
      if (editingTag) {
        await api.updateTag(editingTag.id, form)
      } else {
        await api.createTag(form)
      }
      setShowAdd(false)
      loadTags()
    } catch (err) {
      setError('保存失败: ' + err.message)
    }
  }

  const deleteTag = async (tag) => {
    if (!confirm(`确定删除标签"${tag.name}"？`)) return
    try {
      await api.deleteTag(tag.id)
      loadTags()
    } catch (err) {
      alert('删除失败: ' + err.message)
    }
  }

  const categoryLabels = { domain: '领域', ability: '能力', cooperation: '合作', activity: '活动', custom: '自定义' }

  return (
    <>
      <div className="page-header">
        <h2>标签管理 ({tags.length})</h2>
        <div className="page-header-actions">
          <button className="btn-primary" onClick={startAdd}>+ 新增标签</button>
        </div>
      </div>

      <div className="expert-grid">
        {tags.length === 0 && <div className="empty">暂无标签，点击"新增标签"创建</div>}
        {tags.map(tag => (
          <div key={tag.id} className="expert-card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h3>{tag.name}</h3>
              <span className={`tag ${tag.category}`}>{categoryLabels[tag.category] || tag.category}</span>
            </div>
            <div style={{ color: '#888', fontSize: 12, marginTop: 8, marginBottom: 12 }}>
              {tag.description || '暂无说明'}
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
              <button className="btn-secondary" style={{ padding: '4px 12px', fontSize: 12 }} onClick={() => startEdit(tag)}>编辑</button>
              <button className="btn-secondary" style={{ padding: '4px 12px', fontSize: 12, color: '#ff4d4f' }} onClick={() => deleteTag(tag)}>删除</button>
            </div>
          </div>
        ))}
      </div>

      {showAdd && (
        <div className="modal-overlay" onClick={() => setShowAdd(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()} style={{ maxWidth: 480 }}>
            <div className="modal-header">
              <h2>{editingTag ? '编辑标签' : '新增标签'}</h2>
              <button className="close-btn" onClick={() => setShowAdd(false)}>×</button>
            </div>
            <div className="modal-body">
              {error && <div style={{ color: '#ff4d4f', marginBottom: 12, padding: 8, background: '#fff2f0', borderRadius: 4 }}>{error}</div>}
              <div className="form-row">
                <label>标签名称*</label>
                <input type="text" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="标签名称" />
              </div>
              <div className="form-row">
                <label>分类</label>
                <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                  <option value="domain">领域</option>
                  <option value="ability">能力</option>
                  <option value="cooperation">合作</option>
                  <option value="activity">活动</option>
                  <option value="custom">自定义</option>
                </select>
              </div>
              <div className="form-row">
                <label>说明</label>
                <textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} rows={3} placeholder="标签说明（可选）" />
              </div>
            </div>
            <div style={{ padding: '16px 24px', borderTop: '1px solid #eee', display: 'flex', justifyContent: 'flex-end', gap: 8 }}>
              <button type="button" className="btn-secondary" onClick={() => setShowAdd(false)}>取消</button>
              <button type="button" className="btn-primary" onClick={save}>保存</button>
            </div>
          </div>
        </div>
      )}
    </>
  )
}

// ================================================================
// 数据质量
// ================================================================
function QualityPage({ quality, setQuality }) {
  const [fieldStats, setFieldStats] = useState(null)

  const loadData = () => {
    api.dataQuality().then(setQuality).catch(() => {})
    api.fieldStats().then(setFieldStats).catch(() => {})
  }
  useEffect(() => { loadData() }, [])

  if (!quality) return <div className="empty">加载中...</div>

  return (
    <>
      <div className="page-header">
        <h2>数据质量</h2>
      </div>

      <div className="stats-row">
        <div className="stat-card">
          <div className="value">{quality.total_count}</div>
          <div className="label">专家总数</div>
        </div>
        <div className="stat-card">
          <div className="value" style={{ color: '#52c41a' }}>{quality.completeness_pct}%</div>
          <div className="label">核心字段完整度</div>
        </div>
        <div className="stat-card">
          <div className="value" style={{ color: quality.duplicate_candidates.length > 0 ? '#fa8c16' : '#52c41a' }}>
            {quality.duplicate_candidates.length}
          </div>
          <div className="label">重复候选组</div>
        </div>
      </div>

      <div className="section">
        <h3>各字段填充率</h3>
        {fieldStats && fieldStats.fields.map(f => (
          <div key={f.field} style={{ marginBottom: 12 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4, fontSize: 13 }}>
              <span>{f.label}</span>
              <span style={{ color: f.pct >= 80 ? '#52c41a' : f.pct >= 50 ? '#fa8c16' : '#ff4d4f' }}>{f.filled}/{f.total} ({f.pct}%)</span>
            </div>
            <div className="quality-bar">
              <div className="fill" style={{ width: `${f.pct}%` }} />
            </div>
          </div>
        ))}
      </div>

      <div className="section">
        <h3>缺失字段摘要</h3>
        <div style={{ color: '#666', fontSize: 13, lineHeight: 2 }}>
          缺失姓名: <strong>{quality.missing_name_count}</strong> 人 |
          缺失单位: <strong>{quality.missing_organization_count}</strong> 人 |
          缺失研究方向: <strong>{quality.missing_research_count}</strong> 人
        </div>
      </div>

      {quality.duplicate_candidates.length > 0 && (
        <div className="section">
          <h3>重复候选 ({quality.duplicate_candidates.length} 组)</h3>
          {quality.duplicate_candidates.slice(0, 20).map((dup, i) => (
            <div key={i} style={{ padding: '8px 0', borderBottom: '1px solid #f0f0f0', fontSize: 13 }}>
              {dup.key} ({dup.ids.length} 条)
            </div>
          ))}
        </div>
      )}
    </>
  )
}

// ================================================================
// 硕博联培
// ================================================================
function TrainingPage() {
  const [trainings, setTrainings] = useState([])
  const [loading, setLoading] = useState(true)
  const [statusFilter, setStatusFilter] = useState('')
  const [showAdd, setShowAdd] = useState(false)
  const [editing, setEditing] = useState(null)
  const [error, setError] = useState('')

  const statusOptions = ['强', '中', '弱', '待定']

  const loadData = () => {
    setLoading(true)
    api.listAllTraining(statusFilter || undefined).then(setTrainings).catch(() => {}).finally(() => setLoading(false))
  }
  useEffect(() => { loadData() }, [statusFilter])

  const [form, setForm] = useState({
    candidate_name: '', school: '', college: '', research_topic: '', communication_status: '',
    recommendation_reason: '', blocker_issues: '',
    paper_published: '', eco_support: '', internship_days: '',
  })

  const startAdd = () => {
    setForm({ candidate_name: '', school: '', college: '', research_topic: '', communication_status: '', recommendation_reason: '', blocker_issues: '', paper_published: '', eco_support: '', internship_days: '' })
    setEditing(null)
    setShowAdd(true)
    setError('')
  }

  const startEdit = (t) => {
    setForm({
      candidate_name: t.candidate_name || '',
      school: t.school || '',
      college: t.college || '',
      research_topic: t.research_topic || '',
      communication_status: t.communication_status || '',
      recommendation_reason: t.recommendation_reason || '',
      blocker_issues: t.blocker_issues || '',
      paper_published: t.paper_published || '',
      eco_support: t.eco_support || '',
      internship_days: t.internship_days || '',
    })
    setEditing(t)
    setShowAdd(true)
    setError('')
  }

  const save = async () => {
    if (!form.candidate_name?.trim()) { setError('候选人姓名必填'); return }
    try {
      if (editing) {
        await api.updateTraining(editing.id, form)
      } else {
        // 新建时需要一个 expert_id，这里用 0 表示未关联
        await api.createTraining(1, form)
      }
      setShowAdd(false)
      loadData()
    } catch (err) {
      setError('保存失败: ' + err.message)
    }
  }

  const deleteTraining = async (t) => {
    if (!confirm(`确定删除候选人"${t.candidate_name}"的培养信息？`)) return
    try {
      await api.deleteTraining(t.id)
      loadData()
    } catch (err) {
      alert('删除失败: ' + err.message)
    }
  }

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value })

  return (
    <>
      <div className="page-header">
        <h2>硕博联培 ({trainings.length})</h2>
        <div className="page-header-actions">
          <button className="btn-primary" onClick={startAdd}>+ 新增培养信息</button>
        </div>
      </div>

      <div className="search-bar">
        <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} style={{ minWidth: 140 }}>
          <option value="">全部状态</option>
          {statusOptions.map(s => <option key={s} value={s}>{s}</option>)}
        </select>
      </div>

      {loading ? (
        <div className="empty">加载中...</div>
      ) : trainings.length === 0 ? (
        <div className="empty">暂无培养信息</div>
      ) : (
        <div className="training-list">
          {trainings.map(t => (
            <div key={t.id} className="training-card">
              <div className="training-header">
                <div>
                  <h3>{t.candidate_name || '未命名'}</h3>
                  <div className="training-meta">
                    {t.school && <span>🏫 {t.school}</span>}
                    {t.college && <span>🏛️ {t.college}</span>}
                    {t.communication_status && <span className={`status-badge status-${t.communication_status}`}>{t.communication_status}</span>}
                  </div>
                </div>
                <div className="training-actions">
                  <button className="btn-secondary" style={{ padding: '4px 12px', fontSize: 12 }} onClick={() => startEdit(t)}>编辑</button>
                  <button className="btn-secondary" style={{ padding: '4px 12px', fontSize: 12, color: '#ff4d4f' }} onClick={() => deleteTraining(t)}>删除</button>
                </div>
              </div>
              {t.college && <div className="training-field"><label>所在学院:</label> {t.college}</div>}
              {t.major && <div className="training-field"><label>专业:</label> {t.major}</div>}
              {t.research_topic && <div className="training-field"><label>课题方向:</label> {t.research_topic}</div>}
              {t.recommendation_reason && <div className="training-field"><label>推荐理由:</label> {t.recommendation_reason}</div>}
              {t.blocker_issues && <div className="training-field"><label>卡点:</label> {t.blocker_issues}</div>}
              <div className="training-footer">
                {t.paper_published && <span>📄 论文: {t.paper_published}</span>}
                {t.eco_support && <span>🌱 生态: {t.eco_support}</span>}
                {t.internship_days != null && <span>📅 实习天数: {t.internship_days}</span>}
              </div>
            </div>
          ))}
        </div>
      )}

      {showAdd && (
        <div className="modal-overlay" onClick={() => setShowAdd(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()} style={{ maxWidth: 600 }}>
            <div className="modal-header">
              <h2>{editing ? '编辑培养信息' : '新增培养信息'}</h2>
              <button className="close-btn" onClick={() => setShowAdd(false)}>×</button>
            </div>
            <div className="modal-body">
              {error && <div style={{ color: '#ff4d4f', marginBottom: 12, padding: 8, background: '#fff2f0', borderRadius: 4 }}>{error}</div>}
              <div className="info-grid">
                <div className="info-item"><label>候选人姓名*</label><input type="text" value={form.candidate_name} onChange={set('candidate_name')} /></div>
                <div className="info-item"><label>学校</label><input type="text" value={form.school} onChange={set('school')} /></div>
                <div className="info-item"><label>所在学院</label><input type="text" value={form.college} onChange={set('college')} /></div>
                <div className="info-item"><label>沟通状态</label>
                  <select value={form.communication_status} onChange={set('communication_status')}>
                    <option value="">请选择</option>
                    {statusOptions.map(s => <option key={s} value={s}>{s}</option>)}
                  </select>
                </div>
                <div className="info-item" style={{ gridColumn: '1 / -1' }}><label>课题方向</label><textarea value={form.research_topic} onChange={set('research_topic')} rows={2} /></div>
                <div className="info-item" style={{ gridColumn: '1 / -1' }}><label>推荐理由</label><textarea value={form.recommendation_reason} onChange={set('recommendation_reason')} rows={2} /></div>
                <div className="info-item" style={{ gridColumn: '1 / -1' }}><label>卡点问题</label><textarea value={form.blocker_issues} onChange={set('blocker_issues')} rows={2} /></div>
                <div className="info-item"><label>论文发表</label><input type="text" value={form.paper_published} onChange={set('paper_published')} /></div>
                <div className="info-item"><label>生态支持</label><input type="text" value={form.eco_support} onChange={set('eco_support')} /></div>
                <div className="info-item"><label>实习天数</label><input type="text" value={form.internship_days || ''} onChange={set('internship_days')} placeholder="如：≥250个工作日" /></div>
              </div>
            </div>
            <div style={{ padding: '16px 24px', borderTop: '1px solid #eee', display: 'flex', justifyContent: 'flex-end', gap: 8 }}>
              <button type="button" className="btn-secondary" onClick={() => setShowAdd(false)}>取消</button>
              <button type="button" className="btn-primary" onClick={save}>保存</button>
            </div>
          </div>
        </div>
      )}
    </>
  )
}
