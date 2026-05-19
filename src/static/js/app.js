// 全局变量
let currentRecordType = 'admission';
let currentAnalysisData = null;

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    // 默认显示首页
    showPage('home');
    
    // 初始化管理决策页面的图表
    if (document.getElementById('disease-chart')) {
        initDiseaseChart();
    }
    if (document.getElementById('resource-chart')) {
        initResourceChart();
    }
});

// 页面切换
function showPage(pageName) {
    // 隐藏所有页面
    const pages = document.querySelectorAll('.page-content');
    pages.forEach(page => {
        page.style.display = 'none';
    });
    
    // 显示目标页面
    const targetPage = document.getElementById('page-' + pageName);
    if (targetPage) {
        targetPage.style.display = 'block';
        targetPage.classList.add('fade-in');
    }
    
    // 更新导航栏状态
    const navLinks = document.querySelectorAll('.navbar-nav .nav-link');
    navLinks.forEach(link => {
        link.classList.remove('active');
    });
    
    // 根据页面名称激活对应的导航项
    const pageMap = {
        'home': 0,
        'diagnosis': 1,
        'medical-record': 2,
        'management': 3
    };
    
    if (pageMap[pageName] !== undefined) {
        navLinks[pageMap[pageName]].classList.add('active');
    }
    
    // 如果切换到管理决策页面，初始化图表
    if (pageName === 'management') {
        setTimeout(() => {
            initDiseaseChart();
            initResourceChart();
        }, 100);
    }
}

// 加载演示数据
function loadDemoData(type) {
    const demoData = {
        'cardiac': {
            id: 'DEMO001',
            age: 65,
            gender: '男',
            complaint: '反复胸闷、气促3年，加重伴下肢水肿1周',
            history: '患者3年前无明显诱因出现活动后胸闷、气促，休息后缓解。1周前症状加重，平地步行100米即感不适，夜间不能平卧，伴双下肢水肿。既往有高血压病史10年，糖尿病病史5年。',
            bp: '150/95',
            hr: '92',
            rr: '22',
            temp: '36.8'
        },
        'respiratory': {
            id: 'DEMO002',
            age: 72,
            gender: '女',
            complaint: '咳嗽、咳痰伴发热5天，呼吸困难1天',
            history: '患者5天前受凉后出现咳嗽、咳黄痰，伴发热，体温最高38.5℃。1天前出现呼吸困难，吸氧下仍感气促。既往有COPD病史20年，吸烟史40年。',
            bp: '140/85',
            hr: '105',
            rr: '28',
            temp: '38.2'
        },
        'critical': {
            id: 'DEMO003',
            age: 58,
            gender: '男',
            complaint: '腹痛3天，意识模糊2小时',
            history: '患者3天前出现上腹部剧痛，伴恶心呕吐。2小时前家属发现患者意识模糊，呼之不应。既往有胃溃疡病史。查体：BP 85/50 mmHg，HR 125 bpm，SpO2 88%。',
            bp: '85/50',
            hr: '125',
            rr: '30',
            temp: '38.5'
        }
    };
    
    const data = demoData[type];
    if (!data) return;
    
    // 填充表单
    document.getElementById('patient-id').value = data.id;
    document.getElementById('patient-age').value = data.age;
    document.getElementById('patient-gender').value = data.gender;
    document.getElementById('patient-chief-complaint').value = data.complaint;
    document.getElementById('patient-history').value = data.history;
    document.getElementById('vital-bp').value = '血压: ' + data.bp + ' mmHg';
    document.getElementById('vital-hr').value = '心率: ' + data.hr + ' bpm';
    document.getElementById('vital-rr').value = '呼吸: ' + data.rr + ' 次/分';
    document.getElementById('vital-temp').value = '体温: ' + data.temp + ' ℃';
    
    // 自动切换到诊断页面并分析
    showPage('diagnosis');
    setTimeout(() => analyzeDiagnosis(), 500);
}

// 智能分析
async function analyzeDiagnosis() {
    // 收集患者信息
    const patientData = {
        id: document.getElementById('patient-id').value,
        age: document.getElementById('patient-age').value,
        gender: document.getElementById('patient-gender').value,
        chiefComplaint: document.getElementById('patient-chief-complaint').value,
        history: document.getElementById('patient-history').value,
        vitalSigns: {
            bp: document.getElementById('vital-bp').value,
            hr: document.getElementById('vital-hr').value,
            rr: document.getElementById('vital-rr').value,
            temp: document.getElementById('vital-temp').value
        }
    };
    
    // 显示加载动画
    const loadingModal = new bootstrap.Modal(document.getElementById('loading-modal'));
    loadingModal.show();
    
    // 模拟API调用延迟
    setTimeout(() => {
        // 执行分析
        const results = performAnalysis(patientData);
        currentAnalysisData = results;
        
        // 更新UI
        updateDifferentialResult(results.differential);
        updateSeverityResult(results.severity);
        updateMDTResult(results.mdt);
        updateTreatmentResult(results.treatment);
        updateCriticalAlert(results.critical);
        
        // 隐藏加载动画
        loadingModal.hide();
    }, 2000);
}

// 执行分析（模拟）
function performAnalysis(patientData) {
    // 基于患者信息模拟分析结果
    const hasCardiacSymptoms = patientData.chiefComplaint.includes('胸闷') || 
                               patientData.history.includes('胸闷') ||
                               patientData.chiefComplaint.includes('气促');
    
    const hasRespiratorySymptoms = patientData.chiefComplaint.includes('咳嗽') || 
                                   patientData.history.includes('COPD');
    
    const isCritical = patientData.vitalSigns.bp.includes('85/50') ||
                       patientData.vitalSigns.hr.includes('125');
    
    // 鉴别诊断结果
    const differential = {
        diagnoses: hasCardiacSymptoms ? [
            { rank: 1, name: '充血性心力衰竭', probability: 0.85, evidence: '活动后气促、夜间不能平卧、下肢水肿', icd: 'I50.0' },
            { rank: 2, name: '冠心病', probability: 0.72, evidence: '胸闷、高血压、糖尿病史', icd: 'I25.1' },
            { rank: 3, name: '慢性阻塞性肺疾病急性加重', probability: 0.65, evidence: '气促、可能的肺部疾病史', icd: 'J44.1' }
        ] : hasRespiratorySymptoms ? [
            { rank: 1, name: '社区获得性肺炎', probability: 0.82, evidence: '发热、咳嗽、咳痰、呼吸困难', icd: 'J15.9' },
            { rank: 2, name: 'COPD急性加重', probability: 0.78, evidence: 'COPD病史、呼吸困难', icd: 'J44.1' },
            { rank: 3, name: '支气管哮喘', probability: 0.55, evidence: '呼吸困难、气促', icd: 'J45.9' }
        ] : [
            { rank: 1, name: '需要进一步检查', probability: 0.60, evidence: '症状不典型', icd: 'R69' }
        ],
        analysis: '基于患者主诉、现病史和生命体征进行综合分析'
    };
    
    // 重症评分
    const severity = {
        sofa: {
            score: isCritical ? 8 : 3,
            components: {
                '呼吸': isCritical ? 3 : 0,
                '凝血': 0,
                '肝脏': 0,
                '心血管': isCritical ? 4 : 0,
                '中枢神经': isCritical ? 1 : 0,
                '肾脏': 1
            }
        },
        mews: {
            score: isCritical ? 11 : 4,
            risk: isCritical ? '高危' : '中危'
        },
        apacheII: {
            score: isCritical ? 25 : 12,
            mortality: isCritical ? '45%' : '15%'
        }
    };
    
    // 模拟MDT
    const mdt = {
        participants: ['心内科', '呼吸科', '重症医学科', '药剂科'],
        recommendations: hasCardiacSymptoms ? [
            { department: '心内科', opinion: '建议完善心彩、BNP检查，考虑心力衰竭诊断，建议利尿、扩血管治疗', priority: '高' },
            { department: '呼吸科', opinion: '完善胸部CT，排除肺部感染，建议吸氧、监测血氧', priority: '中' },
            { department: '重症医学科', opinion: '密切监测生命体征，必要时转入ICU，准备无创通气', priority: '高' },
            { department: '药剂科', opinion: '注意利尿剂使用，监测电解质，避免肾功能不全', priority: '中' }
        ] : [
            { department: '相关科室', opinion: '建议进一步完善检查以明确诊断', priority: '高' }
        ]
    };
    
    // 治疗方案
    const treatment = {
        immediate: hasCardiacSymptoms ? [
            '吸氧（2-4 L/min）',
            '利尿剂：呋塞米 20mg IV',
            '扩血管：硝酸甘油静脉滴注',
            '心电监护'
        ] : [
            '完善相关检查',
            '对症支持治疗'
        ],
        medication: hasCardiacSymptoms ? [
            { name: '呋塞米片', dosage: '20mg qd', duration: '7天', reason: '利尿消肿' },
            { name: '依那普利片', dosage: '10mg qd', duration: '长期', reason: '改善预后' },
            { name: '美托洛尔片', dosage: '25mg bid', duration: '长期', reason: '控制心率' }
        ] : [
            { name: '待明确诊断后用药', dosage: '-', duration: '-', reason: '需要进一步检查' }
        ],
        lifestyle: [
            '低盐饮食（<3g/天）',
            '限制液体摄入（<1.5L/天）',
            '适度活动，避免劳累',
            '定期随访'
        ],
        followUp: '1周后门诊随访，复查心彩、电解质'
    };
    
    // 危急值
    const critical = {
        alert: isCritical,
        values: isCritical ? [
            { indicator: '血压', value: '85/50 mmHg', normal: '90/60-140/90', severity: '高危' },
            { indicator: '心率', value: '125 bpm', normal: '60-100', severity: '高危' },
            { indicator: '血氧饱和度', value: '88%', normal: '>95%', severity: '高危' }
        ] : []
    };
    
    return {
        differential,
        severity,
        mdt,
        treatment,
        critical
    };
}

// 更新鉴别诊断结果
function updateDifferentialResult(data) {
    const container = document.getElementById('differential-result');
    
    let html = '<h6><i class="bi bi-clipboard2-pulse"></i> 鉴别诊断结果</h6>';
    html += '<p class="text-muted">' + data.analysis + '</p>';
    
    data.diagnoses.forEach(diagnosis => {
        html += `
        <div class="diagnosis-item fade-in">
            <span class="diagnosis-rank">${diagnosis.rank}</span>
            <strong>${diagnosis.name}</strong>
            <span class="badge bg-primary float-end">概率: ${(diagnosis.probability * 100).toFixed(0)}%</span>
            <br>
            <small class="text-muted">证据: ${diagnosis.evidence}</small>
            <br>
            <small class="text-muted">ICD编码: ${diagnosis.icd}</small>
        </div>`;
    });
    
    container.innerHTML = html;
}

// 更新重症评分结果
function updateSeverityResult(data) {
    const container = document.getElementById('severity-result');
    
    let html = '<h6><i class="bi bi-activity"></i> 重症评分结果</h6>';
    
    // SOFA评分
    html += '<div class="score-display fade-in">';
    html += '<h6>SOFA评分</h6>';
    html += '<div class="score-number">' + data.sofa.score + '</div>';
    html += '<small>分数越高，预后越差（0-24分）</small>';
    html += '</div>';
    
    html += '<h6>SOFA评分明细:</h6>';
    html += '<table class="table table-sm">';
    html += '<thead><tr><th>器官系统</th><th>评分</th></tr></thead>';
    html += '<tbody>';
    for (const [key, value] of Object.entries(data.sofa.components)) {
        html += `<tr><td>${key}</td><td><span class="badge bg-${value >= 2 ? 'danger' : 'success'}">${value}</span></td></tr>`;
    }
    html += '</tbody></table>';
    
    // MEWS评分
    html += '<div class="alert alert-info mt-3 fade-in">';
    html += '<h6>MEWS评分: ' + data.mews.score + ' 分</h6>';
    html += '<p class="mb-0">风险等级: <span class="badge bg-' + (data.mews.risk === '高危' ? 'danger' : 'warning') + '">' + data.mews.risk + '</span></p>';
    html += '</div>';
    
    // APACHE II评分
    html += '<div class="alert alert-warning mt-3 fade-in">';
    html += '<h6>APACHE II评分: ' + data.apacheII.score + ' 分</h6>';
    html += '<p class="mb-0">预测病死率: ' + data.apacheII.mortality + '</p>';
    html += '</div>';
    
    container.innerHTML = html;
}

// 更新MDT结果
function updateMDTResult(data) {
    const container = document.getElementById('mdt-result');
    
    let html = '<h6><i class="bi bi-people"></i> 模拟MDT多学科会诊</h6>';
    html += '<p class="text-muted">参与科室: ' + data.participants.join('、') + '</p>';
    
    data.recommendations.forEach(rec => {
        html += `
        <div class="mdt-department fade-in">
            <h6><i class="bi bi-hospital"></i> ${rec.department}</h6>
            <p>${rec.opinion}</p>
            <span class="badge bg-${rec.priority === '高' ? 'danger' : 'warning'}">优先级: ${rec.priority}</span>
        </div>`;
    });
    
    container.innerHTML = html;
}

// 更新治疗方案
function updateTreatmentResult(data) {
    const container = document.getElementById('treatment-result');
    
    let html = '<h6><i class="bi bi-prescription2"></i> 个性化治疗方案</h6>';
    
    // 紧急处理
    html += '<div class="treatment-plan fade-in">';
    html += '<h6><i class="bi bi-exclamation-circle"></i> 紧急处理</h6>';
    data.immediate.forEach(item => {
        html += '<div><i class="bi bi-check-circle text-success"></i> ' + item + '</div>';
    });
    html += '</div>';
    
    // 药物治疗
    html += '<div class="treatment-plan fade-in mt-3">';
    html += '<h6><i class="bi bi-capsule"></i> 药物治疗方案</h6>';
    html += '<table class="table table-sm">';
    html += '<thead><tr><th>药物</th><th>剂量</th><th>疗程</th><th>理由</th></tr></thead>';
    html += '<tbody>';
    data.medication.forEach(med => {
        html += `<tr>
            <td>${med.name}</td>
            <td>${med.dosage}</td>
            <td>${med.duration}</td>
            <td>${med.reason}</td>
        </tr>`;
    });
    html += '</tbody></table>';
    html += '</div>';
    
    // 生活建议
    html += '<div class="treatment-plan fade-in mt-3">';
    html += '<h6><i class="bi bi-heart"></i> 生活建议</h6>';
    data.lifestyle.forEach(item => {
        html += '<div><i class="bi bi-arrow-right-circle text-info"></i> ' + item + '</div>';
    });
    html += '</div>';
    
    // 随访计划
    html += '<div class="alert alert-success mt-3 fade-in">';
    html += '<h6><i class="bi bi-calendar-check"></i> 随访计划</h6>';
    html += '<p class="mb-0">' + data.followUp + '</p>';
    html += '</div>';
    
    container.innerHTML = html;
}

// 更新危急值预警
function updateCriticalAlert(data) {
    const alert = document.getElementById('critical-alert');
    const values = document.getElementById('critical-values');
    
    if (data.alert && data.values.length > 0) {
        alert.style.display = 'block';
        
        let html = '<ul class="mb-0">';
        data.values.forEach(item => {
            html += `<li><strong>${item.indicator}:</strong> ${item.value} `;
            html += `<span class="badge bg-danger">${item.severity}</span></li>`;
            html += `<small class="text-muted">正常范围: ${item.normal}</small><br>`;
        });
        html += '</ul>';
        
        values.innerHTML = html;
    } else {
        alert.style.display = 'none';
    }
}

// 生成病历文书
function generateRecord(type) {
    currentRecordType = type;
    
    const typeNames = {
        'admission': '入院记录',
        'course': '病程记录',
        'discharge': '出院记录',
        'surgery': '手术记录',
        'consultation': '会诊记录',
        'death': '死亡记录'
    };
    
    document.getElementById('record-title').textContent = typeNames[type] || '文书';
    
    // 模拟生成病历
    const content = generateRecordContent(type);
    document.getElementById('record-content').innerHTML = content;
}

// 生成病历内容
function generateRecordContent(type) {
    const templates = {
        'admission': `
            <div class="record-section fade-in">
                <h6>入院记录</h6>
                <hr>
                <p><strong>患者信息:</strong> 张三，男，65岁，ID: DEMO001</p>
                <p><strong>入院时间:</strong> 2026-05-18 10:30</p>
                <p><strong>主诉:</strong> 反复胸闷、气促3年，加重伴下肢水肿1周</p>
                
                <h6 class="mt-3">现病史</h6>
                <p>患者3年前无明显诱因出现活动后胸闷、气促，休息后缓解。1周前症状加重，平地步行100米即感不适，夜间不能平卧，伴双下肢水肿。既往有高血压病史10年，最高血压160/100mmHg，糖尿病病史5年。</p>
                
                <h6 class="mt-3">体格检查</h6>
                <p>
                    T: 36.8℃ P: 92次/分 R: 22次/分 BP: 150/95mmHg<br>
                    一般情况: 神志清楚，精神可，查体合作<br>
                    心肺: 双肺底可闻及湿性啰音，心率92次/分，律齐，无杂音<br>
                    下肢: 双侧下肢轻度凹陷性水肿
                </p>
                
                <h6 class="mt-3">初步诊断</h6>
                <ol>
                    <li>充血性心力衰竭（NYHA III级）</li>
                    <li>高血压病3级（很高危组）</li>
                    <li>2型糖尿病</li>
                </ol>
                
                <h6 class="mt-3">诊疗计划</h6>
                <ol>
                    <li>完善相关检查（心彩、BNP、电解质等）</li>
                    <li>给予利尿、扩血管、改善预后治疗</li>
                    <li>低盐饮食，限制液体摄入</li>
                    <li>密切监测生命体征</li>
                </ol>
            </div>
        `,
        'course': `
            <div class="record-section fade-in">
                <h6>病程记录</h6>
                <hr>
                <p><strong>记录时间:</strong> 2026-05-19 09:00</p>
                <p><strong>患者:</strong> 张三，男，65岁，ID: DEMO001</p>
                
                <h6 class="mt-3">病情变化</h6>
                <p>患者入院第二天，胸闷、气促症状较前有所缓解，夜间可平卧入睡。双下肢水肿较前减轻。无畏寒发热，无胸痛腹痛。</p>
                
                <h6 class="mt-3">检查结果</h6>
                <p>
                    <strong>心彩:</strong> LVEF 40%，左房增大，室壁运动减弱<br>
                    <strong>BNP:</strong> 1200 pg/ml（明显升高）<br>
                    <strong>电解质:</strong> 血钾 3.8 mmol/L，血钠 140 mmol/L<br>
                    <strong>肾功能:</strong> 肌酐 85 μmol/L，尿素氮 6.5 mmol/L
                </p>
                
                <h6 class="mt-3">诊疗调整</h6>
                <p>
                    1. 继续目前利尿、扩血管治疗方案<br>
                    2. 加用ACEI类药物改善预后<br>
                    3. 监测电解质，注意低钾风险<br>
                    4. 明日复查心彩评估心功能
                </p>
                
                <h6 class="mt-3">上级医师查房意见</h6>
                <p>患者诊断明确，治疗方案合理，继续目前治疗，密切观察病情变化。</p>
            </div>
        `,
        'discharge': `
            <div class="record-section fade-in">
                <h6>出院记录</h6>
                <hr>
                <p><strong>患者:</strong> 张三，男，65岁，ID: DEMO001</p>
                <p><strong>入院时间:</strong> 2026-05-18</p>
                <p><strong>出院时间:</strong> 2026-05-25</p>
                <p><strong>住院天数:</strong> 7天</p>
                
                <h6 class="mt-3">入院诊断</h6>
                <ol>
                    <li>充血性心力衰竭（NYHA III级）</li>
                    <li>高血压病3级（很高危组）</li>
                    <li>2型糖尿病</li>
                </ol>
                
                <h6 class="mt-3">出院诊断</h6>
                <ol>
                    <li>充血性心力衰竭（NYHA II级）</li>
                    <li>高血压病3级（很高危组）</li>
                    <li>2型糖尿病</li>
                </ol>
                
                <h6 class="mt-3">治疗经过</h6>
                <p>入院后给予利尿、扩血管、改善预后等治疗，完善相关检查，病情明显好转。</p>
                
                <h6 class="mt-3">出院情况</h6>
                <p>患者胸闷、气促症状明显缓解，可平卧入睡，双下肢水肿消退。生命体征平稳。</p>
                
                <h6 class="mt-3">出院医嘱</h6>
                <ol>
                    <li>继续口服药物治疗（详见用药清单）</li>
                    <li>低盐饮食，限制液体摄入</li>
                    <li>适度活动，避免劳累</li>
                    <li>1周后门诊随访，复查心彩、电解质</li>
                    <li>如有不适，及时就诊</li>
                </ol>
            </div>
        `,
        'surgery': `
            <div class="record-section fade-in">
                <h6>手术记录</h6>
                <hr>
                <p><strong>患者:</strong> 李四，男，58岁，ID: DEMO004</p>
                <p><strong>手术日期:</strong> 2026-05-18</p>
                
                <h6 class="mt-3">术前诊断</h6>
                <p>胃癌（进展期）</p>
                
                <h6 class="mt-3">手术名称</h6>
                <p>胃癌根治术（远端胃大部切除术+淋巴结清扫术）</p>
                
                <h6 class="mt-3">手术经过</h6>
                <p>
                    1. 患者全麻成功后，取仰卧位，常规消毒铺巾<br>
                    2. 取上腹部正中切口，逐层进腹<br>
                    3. 探查：胃窦部可见5cm×4cm肿物，侵及浆膜层，周围淋巴结肿大<br>
                    4. 游离胃大弯、胃小弯，清扫淋巴结<br>
                    5. 切除远端胃约70%，行Billroth II式吻合<br>
                    6. 仔细检查无活动性出血，放置引流管<br>
                    7. 逐层关腹，手术顺利结束
                </p>
                
                <h6 class="mt-3">术后诊断</h6>
                <p>胃腺癌（pT3N2M0，III期）</p>
                
                <h6 class="mt-3">术后处理</h6>
                <p>1. 重症监护，吸氧<br>2. 抗感染、补液支持治疗<br>3. 胃肠减压，禁食水<br>4. 密切观察生命体征及引流情况</p>
            </div>
        `,
        'consultation': `
            <div class="record-section fade-in">
                <h6>会诊记录</h6>
                <hr>
                <p><strong>患者:</strong> 王五，女，72岁，ID: DEMO005</p>
                <p><strong>会诊时间:</strong> 2026-05-18 15:00</p>
                <p><strong>会诊科室:</strong> 呼吸科 → 心内科</p>
                
                <h6 class="mt-3">会诊原因</h6>
                <p>患者因"咳嗽、气促"入院，胸片提示心影增大，请心内科会诊排除心源性呼吸困难。</p>
                
                <h6 class="mt-3">会诊意见</h6>
                <p>
                    <strong>心内科医师:</strong> 张三 主治医师<br><br>
                    1. 查看患者，阅读相关检查资料<br>
                    2. 体检：双肺底湿啰音，下肢水肿，符合心力衰竭体征<br>
                    3. 建议：完善心彩、BNP检查<br>
                    4. 治疗：加用利尿剂，扩血管药物<br>
                    5. 诊断：考虑充血性心力衰竭，建议转入心内科继续治疗
                </p>
                
                <h6 class="mt-3">处理计划</h6>
                <p>1. 采纳会诊意见，转入心内科<br>2. 完善心脏相关检查<br>3. 调整治疗方案</p>
            </div>
        `,
        'death': `
            <div class="record-section fade-in">
                <h6>死亡记录</h6>
                <hr>
                <p><strong>患者:</strong> 赵六，男，78岁，ID: DEMO006</p>
                <p><strong>入院时间:</strong> 2026-05-10</p>
                <p><strong>死亡时间:</strong> 2026-05-18 23:45</p>
                <p><strong>住院天数:</strong> 8天</p>
                
                <h6 class="mt-3">入院诊断</h6>
                <ol>
                    <li>急性心肌梗死（下壁）</li>
                    <li>心源性休克</li>
                    <li>高血压病3级（很高危组）</li>
                </ol>
                
                <h6 class="mt-3">抢救经过</h6>
                <p>
                    患者入院后给予急诊PCI治疗，术中患者出现心源性休克，给予IABP辅助循环，
                    大剂量血管活性药物维持血压。术后转入ICU，给予机械通气、CRRT等治疗。
                    今日23:45患者心率、血压逐渐下降，经积极抢救仍无效，宣布临床死亡。
                </p>
                
                <h6 class="mt-3">死亡原因</h6>
                <p>心源性休克，多器官功能衰竭</p>
                
                <h6 class="mt-3">死亡诊断</h6>
                <ol>
                    <li>急性心肌梗死（下壁）</li>
                    <li>心源性休克</li>
                    <li>多器官功能衰竭</li>
                    <li>高血压病3级（很高危组）</li>
                    <li>2型糖尿病</li>
                </ol>
                
                <h6 class="mt-3">家属意见</h6>
                <p>家属对抢救过程无异议，同意放弃进一步抢救，签署自动出院知情同意书。</p>
            </div>
        `
    };
    
    return templates[type] || '<p class="text-muted">暂不支持该文书类型</p>';
}

// 下载文书
function downloadRecord() {
    const title = document.getElementById('record-title').textContent;
    const content = document.getElementById('record-content').innerText;
    
    const blob = new Blob([title + '\n\n' + content], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = title + '_' + new Date().getTime() + '.txt';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    alert('文书已下载！');
}

// 打印文书
function printRecord() {
    const content = document.getElementById('record-content').innerHTML;
    const title = document.getElementById('record-title').textContent;
    
    const printWindow = window.open('', '_blank');
    printWindow.document.write(`
        <html>
        <head>
            <title>${title}</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
            <style>
                body { padding: 20px; }
                @media print {
                    body { padding: 0; }
                }
            </style>
        </head>
        <body>
            <h4>${title}</h4>
            <hr>
            ${content}
        </body>
        </html>
    `);
    printWindow.document.close();
    
    setTimeout(() => {
        printWindow.print();
    }, 500);
}

// 初始化病种分布图表
function initDiseaseChart() {
    const ctx = document.getElementById('disease-chart');
    if (!ctx) return;
    
    new Chart(ctx, {
        type: 'pie',
        data: {
            labels: ['心血管疾病', '呼吸系统疾病', '神经系统疾病', '消化系统疾病', '其他疾病'],
            datasets: [{
                data: [35, 25, 15, 12, 13],
                backgroundColor: [
                    '#007bff',
                    '#28a745',
                    '#ffc107',
                    '#17a2b8',
                    '#6c757d'
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

// 初始化医疗资源使用率图表
function initResourceChart() {
    const ctx = document.getElementById('resource-chart');
    if (!ctx) return;
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['普通病房', 'ICU', '手术室', '急诊科', '影像科'],
            datasets: [{
                label: '使用率 (%)',
                data: [78, 85, 65, 92, 70],
                backgroundColor: [
                    'rgba(0, 123, 255, 0.6)',
                    'rgba(220, 53, 69, 0.6)',
                    'rgba(40, 167, 69, 0.6)',
                    'rgba(255, 193, 7, 0.6)',
                    'rgba(23, 162, 184, 0.6)'
                ],
                borderColor: [
                    '#007bff',
                    '#dc3545',
                    '#28a745',
                    '#ffc107',
                    '#17a2b8'
                ],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100
                }
            }
        }
    });
}
