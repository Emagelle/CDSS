# 智能CDSS系统使用指南

本文档提供智能临床决策支持系统（Intelligent CDSS）的详细使用说明。

## 目录

- [快速开始](#快速开始)
- [系统配置](#系统配置)
- [功能使用](#功能使用)
  - [智能鉴别诊断](#智能鉴别诊断)
  - [重症评分](#重症评分)
  - [病历文书生成](#病历文书生成)
  - [管理驾驶舱](#管理驾驶舱)
- [API接口](#api接口)
- [常见问题](#常见问题)

## 快速开始

### 1. 安装依赖

```bash
# 克隆项目
git clone https://github.com/yourusername/intelligent-cdss.git
cd intelligent-cdss

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置系统

```bash
# 复制配置模板
cp config/.env.example config/.env

# 编辑配置文件
# Windows
notepad config/.env

# Linux/Mac
vim config/.env
```

### 3. 初始化数据库

```bash
# 初始化数据库
python scripts/init_db.py
```

### 4. 启动系统

```bash
# 开发环境
python src/main.py

# 生产环境
gunicorn -w 4 -b 0.0.0.0:5000 src.main:app
```

### 5. 访问系统

打开浏览器访问: http://localhost:5000

## 系统配置

### 配置文件说明

系统使用YAML格式配置文件，位于 `config/` 目录：

- `config.yaml` - 主配置文件
- `model_config.yaml` - 大模型配置
- `database_config.yaml` - 数据库配置
- `.env` - 环境变量配置

### 大模型配置

编辑 `config/model_config.yaml`：

```yaml
llm:
  provider: "openai"  # openai, hunyuan, local
  
models:
  openai:
    api_key: "your-api-key"
    models:
      - name: "gpt-4"
        enabled: true
```

### 数据库配置

编辑 `config/database_config.yaml`：

```yaml
postgresql:
  host: "localhost"
  port: 5432
  database: "cdss_db"
  username: "cdss_user"
  password: "cdss_password"
```

## 功能使用

### 智能鉴别诊断

#### 功能说明

根据患者的症状、体征、检查结果，智能推荐可能的诊断方案。

#### 使用示例

```python
from src.intelligent_apps.clinical_diagnosis import DifferentialDiagnosis

# 创建鉴别诊断器
dd = DifferentialDiagnosis()

# 准备患者数据
patient_data = {
    'patient_id': 'P123456',
    'age': 45,
    'gender': 'Male',
    'symptoms': ['胸痛', '气短', '出汗'],
    'vital_signs': {
        'blood_pressure': '150/95',
        'heart_rate': 110,
    }
}

# 执行分析
result = dd.analyze(patient_data)

# 查看结果
print(f"可能的诊断: {result['diagnoses']}")
print(f"推荐检查: {result['recommended_tests']}")
print(f"治疗建议: {result['treatment_suggestions']}")
```

#### 返回结果示例

```json
{
  "patient_id": "P123456",
  "diagnoses": [
    {
      "name": "急性心肌梗死",
      "confidence": 0.95,
      "evidence": "胸痛、出汗、心电图改变"
    }
  ],
  "recommended_tests": ["心电图", "肌钙蛋白", "冠脉造影"],
  "treatment_suggestions": ["立即就医", "抗血小板治疗"],
  "confidence": 0.95
}
```

### 重症评分

#### 功能说明

提供SOFA、MEWS、APACHE II等多种重症评分计算。

#### 使用示例

```python
from src.intelligent_apps.clinical_diagnosis import SeverityScore

# 创建评分器
scorer = SeverityScore()

# 准备患者数据（SOFA评分）
patient_data = {
    'respiration': {'pao2_fio2': 200},
    'coagulation': {'platelets': 120},
    'liver': {'bilirubin': 2.5},
    'cardiovascular': {'map': 65, 'dopamine': 8},
    'cns': {'gcs': 10},
    'renal': {'creatinine': 2.0},
}

# 计算SOFA评分
result = scorer.calculate('SOFA', patient_data)

# 查看结果
print(f"SOFA评分: {result['score']}")
print(f"解释: {result['interpretation']}")
print(f"风险等级: {result['risk_level']}")
```

#### 支持的评分类型

| 评分类型 | 说明 | 分数范围 |
|---------|------|---------|
| SOFA | 序贯器官衰竭评估 | 0-24 |
| MEWS | 改良早期预警评分 | 0-14 |
| APACHE II | 急性生理学和慢性健康状况评分II | 0-71 |

### 病历文书生成

#### 功能说明

自动生成入院记录、病程记录、手术记录、出院小结等各类病历文书。

#### 使用示例

```python
from src.intelligent_apps.medical_record import RecordGenerator

# 创建生成器
generator = RecordGenerator()

# 生成入院记录
result = generator.generate(
    patient_id='P123456',
    record_type='admission'
)

# 查看结果
print(f"文书内容: {result['content']}")
print(f"字数: {result['word_count']}")
print(f"置信度: {result['confidence']}")
```

#### 支持的文书类型

- `admission` - 入院记录
- `progress` - 病程记录
- `surgery` - 手术记录
- `discharge` - 出院小结
- `consultation` - 会诊记录
- `operative` - 术前小结
- `anesthesia` - 麻醉记录
- `icu` - ICU记录
- `nursing` - 护理记录
- `transfer` - 转科记录

### 管理驾驶舱

#### 功能说明

实时展示诊疗质量相关指标和数据，支持多维度分析。

#### 使用示例

```python
from src.intelligent_apps.management import Dashboard

# 创建驾驶舱
dashboard = Dashboard()

# 获取总览数据
overview = dashboard.get_overview(
    start_date='2026-05-01',
    end_date='2026-05-18'
)
print(f"患者总数: {overview['statistics']['total_patients']}")

# 获取科室统计
dept_stats = dashboard.get_department_stats('内科')
print(f"内科患者数: {dept_stats['patient_count']}")

# 获取预警总览
alert_summary = dashboard.get_alert_summary()
print(f"预警总数: {alert_summary['total_alerts']}")

# 获取质量指标
quality = dashboard.get_quality_metrics('department')
print(f"诊断准确率: {quality['metrics']['diagnosis_accuracy']*100:.1f}%")
```

## API接口

### 认证

所有API接口（除登录外）需要在Header中提供Token：

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
     http://localhost:5000/api/patient/P123456
```

### 登录接口

```bash
curl -X POST http://localhost:5000/api/auth/login \
     -H "Content-Type: application/json" \
     -d '{"username": "admin", "password": "admin123"}'
```

### 智能鉴别诊断接口

```bash
curl -X POST http://localhost:5000/api/clinical/differential-diagnosis \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{
           "patient_id": "P123456",
           "symptoms": ["胸痛", "气短"],
           "vital_signs": {"heart_rate": 110}
         }'
```

### 病历生成接口

```bash
curl -X POST http://localhost:5000/api/record/generate \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{
           "patient_id": "P123456",
           "record_type": "admission"
         }'
```

### 管理驾驶舱接口

```bash
curl "http://localhost:5000/api/management/dashboard?start_date=2026-05-01&end_date=2026-05-18" \
     -H "Authorization: Bearer YOUR_TOKEN"
```

## 常见问题

### 1. 大模型调用失败怎么办？

**检查清单：**
- [ ] API Key是否正确配置
- [ ] 网络连接是否正常
- [ ] API额度是否充足
- [ ] 模型名称是否正确

**解决方法：**
```bash
# 测试大模型连接
python -c "from src.knowledge_engine.llm_interface import LLMInterface; llm = LLMInterface(); print(llm.generate('你好'))"
```

### 2. 数据库连接失败怎么办？

**检查清单：**
- [ ] 数据库服务是否启动
- [ ] 连接参数是否正确
- [ ] 用户权限是否足够
- [ ] 防火墙是否允许连接

**解决方法：**
```bash
# 测试数据库连接
python -c "from src.data_layer.database import check_db_connection; print(check_db_connection())"
```

### 3. 如何添加新的诊断规则？

编辑 `src/knowledge_engine/evidence_knowledge_base.py`，使用 `add_knowledge` 方法：

```python
from src.knowledge_engine.evidence_knowledge_base import EvidenceKnowledgeBase

kb = EvidenceKnowledgeBase()
kb.add_knowledge(
    title='新的诊断规则',
    content='规则内容...',
    source='Manual'
)
```

### 4. 系统性能如何优化？

**建议：**
1. 启用Redis缓存
2. 使用Gunicorn多进程
3. 配置Nginx反向代理
4. 优化数据库查询
5. 使用异步任务处理

### 5. 如何部署到生产环境？

**使用Docker Compose：**

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

## 技术支持

- **项目主页**: https://github.com/yourusername/intelligent-cdss
- **问题反馈**: https://github.com/yourusername/intelligent-cdss/issues
- **电子邮件**: your-email@example.com

---

**免责声明**: 本系统供研究和学习使用，不应用于实际临床诊断。实际医疗决策应由专业医师做出。
