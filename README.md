# Intelligent CDSS - 智能临床决策支持系统

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Version](https://img.shields.io/badge/Version-1.0.0-green.svg)](https://github.com/yourusername/intelligent-cdss)

基于大模型的智能临床决策支持系统（Clinical Decision Support System, CDSS），参考徐州医科大学附属医院智能CDSS系统设计，实现覆盖诊疗全流程的医疗质量PDCA闭环管理。

## 📋 目录

- [项目介绍](#项目介绍)
- [核心特性](#核心特性)
- [系统架构](#系统架构)
- [功能列表](#功能列表)
- [环境依赖](#环境依赖)
- [安装部署](#安装部署)
- [快速上手](#快速上手)
- [使用示例](#使用示例)
- [项目结构](#项目结构)
- [测试用例](#测试用例)
- [常见问题](#常见问题)
- [贡献指南](#贡献指南)
- [许可证](#许可证)
- [致谢](#致谢)

## 🎯 项目介绍

Intelligent CDSS 是一个开源的智能临床决策支持系统，旨在帮助医疗机构提升诊疗质量、降低医疗风险、提高工作效率。系统采用"底层数据治理-中层知识引擎-顶层智能应用"的三层架构设计，深度对接HIS、EMR、LIS、PACS等院内业务系统，实现从患者入院到出院的全诊疗流程智能干预。

### 设计理念

- **PDCA闭环管理**：构建覆盖诊疗、书写、质控、管理全环节的医疗质量持续改进闭环
- **无感知嵌入**：智能功能深度融入临床工作流，无需医生额外操作
- **数据驱动**：融合循证医学知识库、院内脱敏数据和大模型推理能力
- **全量智控**：推动医院质控模式从"人工抽查"向"全量智控"转变

## ✨ 核心特性

### 1. 临床诊疗智能辅助

#### 病房端功能
- 🔍 **智能鉴别诊断**：基于患者症状、体征、检查结果智能推荐鉴别诊断方案
- 👥 **模拟MDT多学科会诊**：模拟多学科专家会诊流程，提供综合诊疗建议
- ⚠️ **危重症提示**：实时识别危重症患者，及时推送预警信息
- 💊 **个性化治疗方案推荐**：根据患者具体情况推荐个体化治疗方案
- 📊 **重症评分计算**：快速完成SOFA、MEWS、APACHE II等重症评分
- 🚨 **实时预警推送**：实时推送危急值、术后并发症、院感与传染病预警信息

#### 医技端功能
- ✅ **合理性自动审核**：自动审核检验、检查、手术、用血合理性
- 🚫 **违规操作拦截**：拦截重复检查、禁忌操作等不规范行为
- 📋 **合规校验**：实现全流程诊疗行为合规校验

### 2. 病历书写智能辅助

- 📝 **一键生成病历**：支持一键生成入院记录、病程记录、手术记录、出院小结等10余类病历文书
- 🔗 **数据溯源核查**：文书内容直接调取患者真实诊疗数据且可溯源核查
- ✂️ **灵活生成方式**：支持节选病历和部分生成
- ⏱️ **效率提升**：可将医生病历书写时间减少30%以上

### 3. 管理决策智能辅助

- 📈 **医疗管理驾驶舱**：实时展示预警总览、智能推荐、用户操作等数据
- 📊 **多维度分析**：可按科室、医生、时间多维度分析诊疗质量
- 🎯 **精细化管理**：为精细化管理提供精准数据支撑

## 🏗️ 系统架构

系统采用三层架构设计：

```
┌─────────────────────────────────────────────────────────────┐
│                      顶层智能应用层                          │
├─────────────────────────────────────────────────────────────┤
│  临床诊疗辅助  │  病历书写辅助  │  管理决策辅助            │
└─────────────────────────────────────────────────────────────┘
                              ▲
                              │
┌─────────────────────────────────────────────────────────────┐
│                      中层知识引擎层                          │
├─────────────────────────────────────────────────────────────┤
│  循证医学知识库  │  医学知识图谱  │  大模型推理引擎        │
└─────────────────────────────────────────────────────────────┘
                              ▲
                              │
┌─────────────────────────────────────────────────────────────┐
│                      底层数据治理层                          │
├─────────────────────────────────────────────────────────────┤
│  HIS  │  EMR  │  LIS  │  PACS  │  数据脱敏  │  数据验证  │
└─────────────────────────────────────────────────────────────┘
```

### 数据流图

```
数据采集 → 数据处理 → 知识推理 → 智能决策 → 质量改进
   ↓          ↓          ↓          ↓          ↓
  HIS       清洗       知识库     诊断建议    PDCA闭环
  EMR       脱敏       知识图谱   治疗方案    持续改进
  LIS   →  验证   →  大模型   → 预警信息  →  质量提升
  PACS       标准化     推理        病历生成
```

## 📝 功能列表

### 核心功能模块

| 模块 | 功能 | 状态 | 描述 |
|------|------|------|------|
| 数据集成 | HIS对接 | ✅ 已实现 | 医院信息系统数据对接 |
| 数据集成 | EMR对接 | ✅ 已实现 | 电子病历系统数据对接 |
| 数据集成 | LIS对接 | ✅ 已实现 | 实验室信息系统数据对接 |
| 数据集成 | PACS对接 | ✅ 已实现 | 影像归档和通信系统数据对接 |
| 知识引擎 | 循证医学知识库 | ✅ 已实现 | 基于循证医学的知识库管理 |
| 知识引擎 | 医学知识图谱 | ✅ 已实现 | 医学实体关系图谱构建 |
| 知识引擎 | 大模型推理引擎 | ✅ 已实现 | 基于LLM的智能推理 |
| 临床诊断 | 智能鉴别诊断 | ✅ 已实现 | 基于多维度数据的鉴别诊断 |
| 临床诊断 | 模拟MDT会诊 | ✅ 已实现 | 多学科会诊模拟 |
| 临床诊断 | 危重症提示 | ✅ 已实现 | 危重症早期识别和预警 |
| 临床诊断 | 治疗方案推荐 | ✅ 已实现 | 个性化治疗方案推荐 |
| 临床诊断 | 重症评分 | ✅ 已实现 | SOFA、MEWS、APACHE II等评分 |
| 临床诊断 | 危急值预警 | ✅ 已实现 | 危急值实时推送和预警 |
| 临床诊断 | 并发症预警 | ✅ 已实现 | 术后并发症风险预警 |
| 临床诊断 | 院感预警 | ✅ 已实现 | 医院感染和传染病预警 |
| 医技审核 | 检验合理性审核 | ✅ 已实现 | 检验申请合理性自动审核 |
| 医技审核 | 检查合理性审核 | ✅ 已实现 | 检查申请合理性自动审核 |
| 医技审核 | 手术合理性审核 | ✅ 已实现 | 手术申请合理性自动审核 |
| 医技审核 | 用血合理性审核 | ✅ 已实现 | 用血申请合理性自动审核 |
| 病历书写 | 入院记录生成 | ✅ 已实现 | 一键生成入院记录 |
| 病历书写 | 病程记录生成 | ✅ 已实现 | 一键生成病程记录 |
| 病历书写 | 手术记录生成 | ✅ 已实现 | 一键生成手术记录 |
| 病历书写 | 出院小结生成 | ✅ 已实现 | 一键生成出院小结 |
| 病历书写 | 数据溯源核查 | ✅ 已实现 | 文书内容数据溯源和核查 |
| 管理决策 | 医疗管理驾驶舱 | ✅ 已实现 | 实时数据统计和可视化 |
| 管理决策 | 质量分析 | ✅ 已实现 | 多维度诊疗质量分析 |
| 系统管理 | 数据脱敏 | ✅ 已实现 | 敏感数据脱敏处理 |
| 系统管理 | 权限管控 | ✅ 已实现 | 精细化权限管理 |
| 系统管理 | 操作审计 | ✅ 已实现 | 操作留痕和审计追踪 |

## 🔧 环境依赖

### 基础环境

- **操作系统**: Linux / Windows / macOS
- **Python版本**: 3.9+
- **数据库**: PostgreSQL 12+ / MySQL 8.0+ / 达梦数据库（国产化支持）
- **缓存**: Redis 6.0+

### Python依赖包

```
torch>=1.13.0
transformers>=4.30.0
flask>=2.3.0
gunicorn>=20.1.0
sqlalchemy>=2.0.0
alembic>=1.10.0
redis>=4.5.0
pymysql>=1.1.0
psycopg2-binary>=2.9.0
pandas>=1.5.0
numpy>=1.24.0
scikit-learn>=1.3.0
pydantic>=2.0.0
python-dotenv>=1.0.0
requests>=2.31.0
PyPDF2>=3.0.0
python-docx>=0.8.11
openpyxl>=3.1.0
```

### 可选依赖（大模型支持）

```
openai>=1.0.0           # OpenAI API
langchain>=0.1.0        # LangChain框架
chromadb>=0.4.0         # 向量数据库
faiss-cpu>=1.7.4        # FAISS向量检索
```

### 国产化适配（可选）

- **算力平台**: 华为昇腾
- **操作系统**: 麒麟操作系统
- **数据库**: 达梦数据库

## 🚀 安装部署

### 方式一：快速部署（Docker）

```bash
# 1. 克隆项目
git clone https://github.com/yourusername/intelligent-cdss.git
cd intelligent-cdss

# 2. 配置环境变量
cp config/.env.example config/.env
# 编辑 config/.env 文件，配置相关参数

# 3. 使用Docker Compose启动
docker-compose up -d

# 4. 访问系统
# 浏览器打开: http://localhost:5000
```

### 方式二：手动部署

#### 1. 克隆项目

```bash
git clone https://github.com/yourusername/intelligent-cdss.git
cd intelligent-cdss
```

#### 2. 创建虚拟环境

```bash
# 使用 conda
conda create -n cdss python=3.9
conda activate cdss

# 或使用 venv
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

#### 3. 安装依赖

```bash
pip install -r requirements.txt
```

#### 4. 配置数据库

```bash
# 创建数据库
createdb cdss_db  # PostgreSQL
# 或
mysql -u root -p -e "CREATE DATABASE cdss_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 配置数据库连接
cp config/database_config.yaml.example config/database_config.yaml
# 编辑配置文件，填写数据库连接信息
```

#### 5. 初始化数据库

```bash
# 运行数据库迁移
python scripts/db_migrate.py init
python scripts/db_migrate.py upgrade
```

#### 6. 配置系统

```bash
# 复制配置模板
cp config/config.yaml.example config/config.yaml
cp config/model_config.yaml.example config/model_config.yaml

# 编辑配置文件，根据需要修改参数
```

#### 7. 启动系统

```bash
# 开发环境
python src/main.py

# 生产环境
gunicorn -w 4 -b 0.0.0.0:5000 src.main:app
```

## 🌐 Web DEMO 演示

系统提供了完整的Web界面演示，让您无需编写代码即可体验所有功能！

### 启动Web DEMO

**Windows用户**:
```bash
# 双击运行启动脚本
start_demo.bat
```

**Linux/Mac用户**:
```bash
# 添加执行权限并运行
chmod +x start_demo.sh
./start_demo.sh
```

**手动启动**:
```bash
# 安装依赖
pip install -r requirements.txt

# 启动Web服务器
cd src
python main.py
```

**访问系统**: 打开浏览器，访问 `http://localhost:5000`

### DEMO功能体验

启动后，您将看到完整的Web界面：

1. **首页**: 系统介绍和三层架构展示
2. **智能诊断**: 
   - 输入患者信息（或点击"快速演示"加载示例数据）
   - 点击"开始智能分析"
   - 查看：鉴别诊断、重症评分、模拟MDT、治疗方案、危急值预警

3. **病历书写**:
   - 选择文书类型（入院记录、病程记录等）
   - 自动生成规范的病历文书
   - 支持下载和打印

4. **管理决策**:
   - 医疗管理驾驶舱数据可视化
   - 病种分布统计
   - 医疗资源使用监控
   - AI管理建议

### 快速体验建议

1. 点击"智能诊断"标签页
2. 点击"快速演示"中的任意按钮（如"心血管疾病Demo"）
3. 等待系统自动加载数据并分析
4. 查看各个标签页的分析结果

---

## 💡 快速上手（API方式）

### 1. 系统登录

```python
import requests

# 登录系统
response = requests.post('http://localhost:5000/api/auth/login', json={
    'username': 'admin',
    'password': 'admin123'
})
token = response.json()['token']
```

### 2. 智能鉴别诊断

```python
# 调用智能鉴别诊断接口
headers = {'Authorization': f'Bearer {token}'}
response = requests.post('http://localhost:5000/api/clinical/differential-diagnosis', 
    headers=headers,
    json={
        'patient_id': 'P123456',
        'symptoms': ['发热', '咳嗽', '乏力'],
        'vital_signs': {
            'temperature': 38.5,
            'heart_rate': 95,
            'respiratory_rate': 20
        }
    }
)
print(response.json())
```

### 3. 生成病历文书

```python
# 生成入院记录
response = requests.post('http://localhost:5000/api/record/generate',
    headers=headers,
    json={
        'patient_id': 'P123456',
        'record_type': 'admission',
        'template_id': 'template_001'
    }
)
print(response.json())
```

### 4. 查询管理驾驶舱数据

```python
# 获取诊疗质量统计
response = requests.get('http://localhost:5000/api/management/dashboard',
    headers=headers,
    params={
        'department': '内科',
        'start_date': '2026-01-01',
        'end_date': '2026-01-31'
    }
)
print(response.json())
```

## 📖 使用示例

### 示例1：完整的临床诊断流程

```python
from src.intelligent_apps.clinical_diagnosis import DifferentialDiagnosis

# 初始化鉴别诊断模块
dd = DifferentialDiagnosis()

# 输入患者信息
patient_data = {
    'patient_id': 'P123456',
    'age': 45,
    'gender': 'Male',
    'symptoms': ['胸痛', '气短', '出汗'],
    'vital_signs': {
        'blood_pressure': '150/95',
        'heart_rate': 110,
        'respiratory_rate': 22
    },
    'lab_results': {
        'troponin': 0.8,
        'ck_mb': 45
    }
}

# 获取鉴别诊断建议
result = dd.analyze(patient_data)
print(f"可能的诊断: {result['diagnoses']}")
print(f"推荐检查: {result['recommended_tests']}")
print(f"治疗方案: {result['treatment_plan']}")
```

### 示例2：病历文书批量生成

```python
from src.intelligent_apps.medical_record import RecordGenerator

# 初始化病历生成器
generator = RecordGenerator()

# 批量生成病历
patients = ['P123456', 'P789012', 'P345678']
for patient_id in patients:
    # 生成入院记录
    admission_note = generator.generate(
        patient_id=patient_id,
        record_type='admission'
    )
    
    # 生成病程记录
    progress_note = generator.generate(
        patient_id=patient_id,
        record_type='progress'
    )
    
    print(f"患者 {patient_id} 的病历已生成")
```

### 示例3：管理驾驶舱数据可视化

```python
from src.intelligent_apps.management import Dashboard

# 初始化驾驶舱
dashboard = Dashboard()

# 获取科室质量分析
quality_data = dashboard.get_department_quality(
    department='内科',
    start_date='2026-05-01',
    end_date='2026-05-18'
)

# 可视化展示
import matplotlib.pyplot as plt

plt.figure(figsize=(10, 6))
plt.bar(quality_data['metrics'], quality_data['values'])
plt.title('内科诊疗质量分析')
plt.show()
```

## 📂 项目结构

```
intelligent-cdss/
├── src/                          # 源代码目录
│   ├── data_layer/               # 底层数据治理层
│   │   ├── __init__.py
│   │   ├── data_connector.py     # 数据源连接器
│   │   ├── data_processor.py     # 数据处理和脱敏
│   │   ├── data_validator.py     # 数据验证
│   │   └── etl_pipeline.py       # ETL数据处理管道
│   ├── knowledge_engine/         # 中层知识引擎层
│   │   ├── __init__.py
│   │   ├── evidence_knowledge_base.py  # 循证医学知识库
│   │   ├── medical_knowledge_graph.py   # 医学知识图谱
│   │   ├── reasoning_engine.py          # 推理引擎
│   │   └── llm_interface.py             # 大模型接口
│   ├── intelligent_apps/         # 顶层智能应用层
│   │   ├── __init__.py
│   │   ├── clinical_diagnosis/  # 临床诊疗智能辅助
│   │   │   ├── __init__.py
│   │   │   ├── differential_diagnosis.py
│   │   │   ├── mdt_consultation.py
│   │   │   ├── critical_care_alert.py
│   │   │   ├── treatment_recommendation.py
│   │   │   └── severity_score.py
│   │   ├── medical_record/      # 病历书写智能辅助
│   │   │   ├── __init__.py
│   │   │   ├── record_generator.py
│   │   │   └── data_traceability.py
│   │   └── management/         # 管理决策智能辅助
│   │       ├── __init__.py
│   │       ├── dashboard.py
│   │       └── quality_analytics.py
│   ├── integration/              # 系统集成模块
│   │   ├── __init__.py
│   │   ├── his_connector.py     # HIS系统对接
│   │   ├── emr_connector.py     # EMR系统对接
│   │   ├── lis_connector.py     # LIS系统对接
│   │   └── pacs_connector.py    # PACS系统对接
│   ├── common/                   # 公共模块
│   │   ├── __init__.py
│   │   ├── config.py            # 配置管理
│   │   ├── logger.py            # 日志管理
│   │   ├── utils.py             # 工具函数
│   │   └── security.py          # 安全工具
│   └── main.py                   # 主程序入口
├── tests/                        # 测试用例
│   ├── __init__.py
│   ├── test_data_layer/
│   ├── test_knowledge_engine/
│   ├── test_intelligent_apps/
│   └── test_integration/
├── docs/                         # 文档
│   ├── architecture.md           # 架构设计文档
│   ├── api_reference.md          # API参考文档
│   ├── deployment_guide.md      # 部署指南
│   └── user_manual.md           # 用户手册
├── config/                       # 配置文件
│   ├── config.yaml              # 主配置文件
│   ├── model_config.yaml        # 模型配置
│   ├── database_config.yaml     # 数据库配置
│   └── .env.example             # 环境变量模板
├── docker/                       # Docker配置
│   ├── Dockerfile
│   └── docker-compose.yml
├── scripts/                      # 脚本工具
│   ├── db_migrate.py            # 数据库迁移脚本
│   ├── init_db.py               # 数据库初始化脚本
│   └── setup.sh                 # 安装脚本
├── requirements.txt              # Python依赖
├── README.md                     # 项目说明文档
├── LICENSE                       # 许可证
└── .gitignore                    # Git忽略文件
```

## 🧪 测试用例

### 运行测试

```bash
# 运行所有测试
pytest tests/

# 运行特定模块测试
pytest tests/test_data_layer/
pytest tests/test_knowledge_engine/
pytest tests/test_intelligent_apps/

# 生成测试覆盖率报告
pytest --cov=src --cov-report=html
```

### 测试用例示例

```python
# tests/test_intelligent_apps/test_clinical_diagnosis.py

import pytest
from src.intelligent_apps.clinical_diagnosis import DifferentialDiagnosis

def test_differential_diagnosis():
    """测试智能鉴别诊断功能"""
    dd = DifferentialDiagnosis()
    
    # 准备测试数据
    patient_data = {
        'patient_id': 'TEST001',
        'age': 45,
        'gender': 'Male',
        'symptoms': ['胸痛', '气短'],
        'vital_signs': {
            'blood_pressure': '150/95',
            'heart_rate': 110
        }
    }
    
    # 执行测试
    result = dd.analyze(patient_data)
    
    # 验证结果
    assert 'diagnoses' in result
    assert len(result['diagnoses']) > 0
    assert 'recommended_tests' in result
    assert 'treatment_plan' in result

def test_severity_score():
    """测试重症评分功能"""
    from src.intelligent_apps.clinical_diagnosis.severity_score import SeverityScore
    
    scorer = SeverityScore()
    
    # 测试SOFA评分
    patient_data = {
        'respiration': {'pao2_fio2': 200, 'ventilation': 1},
        'coagulation': {'platelets': 120},
        'liver': {'bilirubin': 2.5},
        'cardiovascular': {'map': 55, 'dopamine': 5},
        'cns': {'gcs': 10},
        'renal': {'creatinine': 2.0, 'urine_output': 300}
    }
    
    sofa_score = scorer.calculate_sofa(patient_data)
    assert 0 <= sofa_score <= 24
```

## ❓ 常见问题

### Q1: 系统支持哪些数据库？

**A**: 系统支持多种数据库：
- PostgreSQL 12+
- MySQL 8.0+
- 达梦数据库（国产化支持）

可通过修改 `config/database_config.yaml` 配置不同的数据库。

### Q2: 如何对接医院现有的HIS系统？

**A**: 系统提供了标准的数据接口，可通过以下方式对接：
1. 使用提供的HIS连接器（`src/integration/his_connector.py`）
2. 根据HIS系统接口文档，实现数据抽取和转换
3. 配置数据映射关系

详细文档请参考 `docs/integration_guide.md`。

### Q3: 系统是否支持国产化和信创环境？

**A**: 是的，系统支持完整的国产化适配：
- **算力平台**: 华为昇腾
- **操作系统**: 麒麟操作系统
- **数据库**: 达梦数据库

### Q4: 如何配置大模型？

**A**: 编辑 `config/model_config.yaml` 文件，配置大模型参数：

```yaml
llm:
  provider: "openai"  # 或 "hunyuan", "local"
  model: "gpt-4"
  api_key: "your-api-key"
  api_base: "https://api.openai.com/v1"
```

### Q5: 系统性能如何？能支持多少并发用户？

**A**: 系统性能取决于部署配置：
- **小型部署**（1台服务器）: 支持50-100并发用户
- **中型部署**（3台服务器）: 支持200-500并发用户
- **大型部署**（集群部署）: 支持1000+并发用户

建议使用负载均衡和Redis缓存提升性能。

### Q6: 如何保证数据安全？

**A**: 系统通过以下机制保证数据安全：
1. **数据脱敏**: 敏感数据自动脱敏处理
2. **权限管控**: 精细化权限管理，基于角色的访问控制
3. **操作审计**: 所有操作留痕，支持审计追踪
4. **数据加密**: 敏感数据加密存储和传输
5. **私有化部署**: 数据全程留存医院内网

### Q7: 病历生成的内容是否准确？如何验证？

**A**: 系统生成的病历内容基于患者真实诊疗数据，并提供数据溯源功能：
1. 所有生成内容均可追溯到原始数据源
2. 提供数据核查界面，医生可核对和修正
3. 系统会标注生成内容的置信度
4. 建议医生对生成内容进行审核后再使用

### Q8: 如何更新医学知识库？

**A**: 知识库更新方式：
1. **自动更新**: 配置定期从权威医学数据库同步
2. **手动更新**: 通过管理界面上传知识库文件
3. **API更新**: 调用知识库管理API进行更新

详细操作请参考 `docs/knowledge_base_management.md`。

## 🤝 贡献指南

我们欢迎任何形式的贡献！

### 贡献流程

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

### 代码规范

- 遵循 PEP 8 代码规范
- 添加适当的代码注释
- 编写对应的测试用例
- 更新相关文档

### 报告Bug

请使用 GitHub Issues 报告Bug，包含以下信息：
- 问题描述
- 复现步骤
- 预期行为
- 实际行为
- 环境信息（OS、Python版本等）

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- 徐州医科大学附属医院 - 提供系统设计参考
- 惠每科技 - CDSS系统实现参考
- 开源社区 - 提供各种优秀的开源工具和库

## 📧 联系方式

- 项目主页：https://github.com/yourusername/intelligent-cdss
- 问题反馈：https://github.com/yourusername/intelligent-cdss/issues
- 电子邮件：your-email@example.com

---

**免责声明**: 本系统供研究和学习使用，不应用于实际临床诊断。实际医疗决策应由专业医师做出。
