const buildDetailRows = ({ projectName, subjectName, unit, baseQuantity, basePrice }) => {
  const templates = [
    ['主体结构工程', `${subjectName}分部分项工程-地上主体`, '现浇构件、楼板、梁柱', 0.18, 1.02],
    ['主体结构工程', `${subjectName}分部分项工程-地下室`, '底板、承台、基础梁', 0.12, 0.96],
    ['主体结构工程', `${subjectName}分部分项工程-标准层`, '标准层墙柱、梁板', 0.22, 1.08],
    ['主体结构工程', `${subjectName}分部分项工程-屋面层`, '屋面板、女儿墙、构造柱', 0.08, 1.1],
    ['二次结构工程', `${subjectName}分部分项工程-附属构件`, '楼梯、构造件、节点加强', 0.06, 0.91],
    ['零星工程', `${subjectName}分部分项工程-零星及损耗`, '零星部位、损耗、措施摊销', 0.04, 0.88]
  ]

  return templates.map(([divisionName, subitemName, feature, ratio, priceFactor], index) => {
    const quantity = Number((baseQuantity * ratio).toFixed(3))
    const taxUnitPrice = Number((basePrice * priceFactor).toFixed(2))
    const amountTax = Number((quantity * taxUnitPrice).toFixed(2))
    const amountNoTax = Number((amountTax / 1.09).toFixed(2))

    return {
      sequence: index + 1,
      project_name: projectName,
      division_name: divisionName,
      subitem_name: subitemName,
      item_code: `[项目特征] ${feature}`,
      unit,
      quantity,
      tax_unit_price: taxUnitPrice,
      amount_no_tax: amountNoTax,
      amount_tax: amountTax
    }
  })
}

export const subjectTreeData = [
  {
    code: 'A',
    label: '项目成本',
    children: [
      {
        code: 'A04',
        label: '建筑安装工程费',
        children: [
          {
            code: 'A0401',
            label: '地下工程',
            children: [
              { code: 'A040101', label: '基坑围护' },
              { code: 'A040102', label: '桩基工程' },
              { code: 'A040104', label: '土石方工程' },
              { code: 'A040197', label: '其他' }
            ]
          },
          {
            code: 'A0402',
            label: '结构工程',
            children: [
              {
                code: 'A040201',
                label: '混凝土结构',
                children: [
                  { code: 'A04020101', label: '钢筋' },
                  { code: 'A04020102', label: '混凝土' },
                  { code: 'A04020103', label: '模板' }
                ]
              },
              { code: 'A040202', label: '钢结构' }
            ]
          },
          {
            code: 'A0403',
            label: '建筑工程',
            children: [
              { code: 'A040301', label: '屋面及防水' },
              { code: 'A040302', label: '外墙面' },
              { code: 'A040303', label: '地坪' },
              { code: 'A040304', label: '砌筑工程' },
              { code: 'A040305', label: '内墙面' },
              { code: 'A040306', label: '天棚' },
              { code: 'A040307', label: '门窗工程' },
              { code: 'A040308', label: '栏杆' }
            ]
          }
        ]
      }
    ]
  }
]

export const subjectMockRecords = [
  {
    id: 'steel-1',
    subjectCode: 'A04020101',
    subjectName: '钢筋',
    subjectPathCodes: ['A', 'A04', 'A0402', 'A040201', 'A04020101'],
    projectName: '北京大兴国际机场东航基地项目一期',
    projectCode: 'XM-BJ-001',
    badgeLabel: '北京\n大兴',
    region: '北京市',
    businessName: '商业',
    professionalType: '土建',
    structureType: '框架结构',
    foundationType: '筏板基础',
    columnGrid: '8.4m×8.4m',
    hasBasement: '有地下室',
    totalArea: 3995.04,
    totalCost: 2160,
    costIndex: 540.54,
    floorCount: 3,
    planningHeight: 18,
    floorHeight: 5.4,
    quotedAt: '2025-09-09',
    metrics: {
      建筑单方: { label: '单方指标值', value: 540.54, unit: '元/㎡' },
      单价: { label: '单位造价指标', value: 3622.67, unit: '元/t' },
      含量: { label: '含量指标', value: 0.063, unit: 't/㎡' },
      综合单价: { label: '综合单价', value: 5630.25, unit: '元/t' }
    },
    detailRows: buildDetailRows({
      projectName: '北京大兴国际机场东航基地项目一期',
      subjectName: '钢筋',
      unit: 't',
      baseQuantity: 412.68,
      basePrice: 5630.25
    })
  },
  {
    id: 'steel-2',
    subjectCode: 'A04020101',
    subjectName: '钢筋',
    subjectPathCodes: ['A', 'A04', 'A0402', 'A040201', 'A04020101'],
    projectName: '北京大兴国际机场东航基地项目二期',
    projectCode: 'XM-BJ-002',
    badgeLabel: '北京\n顺义',
    region: '北京市',
    businessName: '办公',
    professionalType: '土建',
    structureType: '框架-核心筒',
    foundationType: '桩基础',
    columnGrid: '9m×9m',
    hasBasement: '有地下室',
    totalArea: 3718.72,
    totalCost: 2086,
    costIndex: 783.94,
    floorCount: 4,
    planningHeight: 24,
    floorHeight: 5.1,
    quotedAt: '2025-09-09',
    metrics: {
      建筑单方: { label: '单方指标值', value: 783.94, unit: '元/㎡' },
      单价: { label: '单位造价指标', value: 3895.12, unit: '元/t' },
      含量: { label: '含量指标', value: 0.072, unit: 't/㎡' },
      综合单价: { label: '综合单价', value: 5749.71, unit: '元/t' }
    },
    detailRows: buildDetailRows({
      projectName: '北京大兴国际机场东航基地项目二期',
      subjectName: '钢筋',
      unit: 't',
      baseQuantity: 446.52,
      basePrice: 5749.71
    })
  },
  {
    id: 'steel-3',
    subjectCode: 'A04020101',
    subjectName: '钢筋',
    subjectPathCodes: ['A', 'A04', 'A0402', 'A040201', 'A04020101'],
    projectName: '北京大兴国际机场东航基地项目三期',
    projectCode: 'XM-BJ-003',
    badgeLabel: '北京\n大兴',
    region: '北京市',
    businessName: '商业',
    professionalType: '土建',
    structureType: '框架结构',
    foundationType: '筏板基础',
    columnGrid: '8m×8m',
    hasBasement: '无地下室',
    totalArea: 27984.37,
    totalCost: 15720,
    costIndex: 520.69,
    floorCount: 2,
    planningHeight: 12,
    floorHeight: 6,
    quotedAt: '2025-09-09',
    metrics: {
      建筑单方: { label: '单方指标值', value: 520.69, unit: '元/㎡' },
      单价: { label: '单位造价指标', value: 3510.44, unit: '元/t' },
      含量: { label: '含量指标', value: 0.058, unit: 't/㎡' },
      综合单价: { label: '综合单价', value: 5308.91, unit: '元/t' }
    },
    detailRows: buildDetailRows({
      projectName: '北京大兴国际机场东航基地项目三期',
      subjectName: '钢筋',
      unit: 't',
      baseQuantity: 368.31,
      basePrice: 5308.91
    })
  },
  {
    id: 'concrete-1',
    subjectCode: 'A04020102',
    subjectName: '混凝土',
    subjectPathCodes: ['A', 'A04', 'A0402', 'A040201', 'A04020102'],
    projectName: '上海临港研发办公项目',
    projectCode: 'XM-SH-001',
    badgeLabel: '上海\n临港',
    region: '上海市',
    businessName: '办公',
    professionalType: '土建',
    structureType: '框架-核心筒',
    foundationType: '桩基础',
    columnGrid: '9m×9m',
    hasBasement: '有地下室',
    totalArea: 18650,
    totalCost: 12400,
    costIndex: 664.85,
    floorCount: 8,
    planningHeight: 42,
    floorHeight: 4.8,
    quotedAt: '2025-08-18',
    metrics: {
      建筑单方: { label: '单方指标值', value: 664.85, unit: '元/㎡' },
      单价: { label: '单位造价指标', value: 612.3, unit: '元/m³' },
      含量: { label: '含量指标', value: 0.41, unit: 'm³/㎡' },
      综合单价: { label: '综合单价', value: 728.16, unit: '元/m³' }
    },
    detailRows: buildDetailRows({
      projectName: '上海临港研发办公项目',
      subjectName: '混凝土',
      unit: 'm³',
      baseQuantity: 5120.4,
      basePrice: 728.16
    })
  },
  {
    id: 'concrete-2',
    subjectCode: 'A04020102',
    subjectName: '混凝土',
    subjectPathCodes: ['A', 'A04', 'A0402', 'A040201', 'A04020102'],
    projectName: '深圳湾总部基地办公楼项目',
    projectCode: 'XM-SZ-001',
    badgeLabel: '深圳\n南山',
    region: '广东省深圳市',
    businessName: '办公',
    professionalType: '土建',
    structureType: '框剪结构',
    foundationType: '筏板基础',
    columnGrid: '8.4m×8.4m',
    hasBasement: '有地下室',
    totalArea: 25400,
    totalCost: 18650,
    costIndex: 734.12,
    floorCount: 12,
    planningHeight: 68,
    floorHeight: 4.5,
    quotedAt: '2025-07-03',
    metrics: {
      建筑单方: { label: '单方指标值', value: 734.12, unit: '元/㎡' },
      单价: { label: '单位造价指标', value: 645.5, unit: '元/m³' },
      含量: { label: '含量指标', value: 0.46, unit: 'm³/㎡' },
      综合单价: { label: '综合单价', value: 762.84, unit: '元/m³' }
    },
    detailRows: buildDetailRows({
      projectName: '深圳湾总部基地办公楼项目',
      subjectName: '混凝土',
      unit: 'm³',
      baseQuantity: 6642.8,
      basePrice: 762.84
    })
  },
  {
    id: 'pile-1',
    subjectCode: 'A040102',
    subjectName: '桩基工程',
    subjectPathCodes: ['A', 'A04', 'A0401', 'A040102'],
    projectName: '杭州未来科技城产业园项目',
    projectCode: 'XM-HZ-001',
    badgeLabel: '杭州\n余杭',
    region: '浙江省杭州市',
    businessName: '商业',
    professionalType: '基础',
    structureType: '框架结构',
    foundationType: '桩基础',
    columnGrid: '8m×8m',
    hasBasement: '有地下室',
    totalArea: 32800,
    totalCost: 15200,
    costIndex: 463.27,
    floorCount: 6,
    planningHeight: 32,
    floorHeight: 5.1,
    quotedAt: '2025-06-21',
    metrics: {
      建筑单方: { label: '单方指标值', value: 463.27, unit: '元/㎡' },
      单价: { label: '单位造价指标', value: 398.26, unit: '元/m' },
      含量: { label: '含量指标', value: 0.95, unit: 'm/㎡' },
      综合单价: { label: '综合单价', value: 428.52, unit: '元/m' }
    },
    detailRows: buildDetailRows({
      projectName: '杭州未来科技城产业园项目',
      subjectName: '桩基工程',
      unit: 'm',
      baseQuantity: 9720,
      basePrice: 428.52
    })
  },
  {
    id: 'roof-1',
    subjectCode: 'A040301',
    subjectName: '屋面及防水',
    subjectPathCodes: ['A', 'A04', 'A0403', 'A040301'],
    projectName: '成都高新区研发楼项目',
    projectCode: 'XM-CD-001',
    badgeLabel: '成都\n高新',
    region: '四川省成都市',
    businessName: '办公',
    professionalType: '建筑',
    structureType: '框架结构',
    foundationType: '独立基础',
    columnGrid: '7.2m×7.2m',
    hasBasement: '无地下室',
    totalArea: 14860,
    totalCost: 6820,
    costIndex: 318.6,
    floorCount: 5,
    planningHeight: 26,
    floorHeight: 4.2,
    quotedAt: '2025-05-15',
    metrics: {
      建筑单方: { label: '单方指标值', value: 318.6, unit: '元/㎡' },
      单价: { label: '单位造价指标', value: 78.36, unit: '元/㎡' },
      含量: { label: '含量指标', value: 1.12, unit: '㎡/㎡' },
      综合单价: { label: '综合单价', value: 96.42, unit: '元/㎡' }
    },
    detailRows: buildDetailRows({
      projectName: '成都高新区研发楼项目',
      subjectName: '屋面及防水',
      unit: '㎡',
      baseQuantity: 8620,
      basePrice: 96.42
    })
  },
  {
    id: 'wall-1',
    subjectCode: 'A040302',
    subjectName: '外墙面',
    subjectPathCodes: ['A', 'A04', 'A0403', 'A040302'],
    projectName: '苏州工业园区公寓项目',
    projectCode: 'XM-SZHOU-001',
    badgeLabel: '苏州\n园区',
    region: '江苏省苏州市',
    businessName: '住宅',
    professionalType: '建筑',
    structureType: '剪力墙结构',
    foundationType: '筏板基础',
    columnGrid: '6m×6m',
    hasBasement: '有地下室',
    totalArea: 22600,
    totalCost: 9140,
    costIndex: 404.42,
    floorCount: 18,
    planningHeight: 56,
    floorHeight: 3.2,
    quotedAt: '2025-04-28',
    metrics: {
      建筑单方: { label: '单方指标值', value: 404.42, unit: '元/㎡' },
      单价: { label: '单位造价指标', value: 142.68, unit: '元/㎡' },
      含量: { label: '含量指标', value: 1.36, unit: '㎡/㎡' },
      综合单价: { label: '综合单价', value: 168.95, unit: '元/㎡' }
    },
    detailRows: buildDetailRows({
      projectName: '苏州工业园区公寓项目',
      subjectName: '外墙面',
      unit: '㎡',
      baseQuantity: 12480,
      basePrice: 168.95
    })
  }
]

const inRange = (value, min, max) => {
  const numericValue = Number(value)

  if (min !== null && min !== undefined && min !== '' && numericValue < Number(min)) {
    return false
  }

  if (max !== null && max !== undefined && max !== '' && numericValue > Number(max)) {
    return false
  }

  return true
}

export const matchesSubjectFilters = (record, filters = {}) => {
  if (filters.businessType && record.businessName !== filters.businessType) return false
  if (filters.projectName && !String(record.projectName).includes(String(filters.projectName).trim())) return false
  if (filters.structureType && record.structureType !== filters.structureType) return false
  if (filters.foundationType && record.foundationType !== filters.foundationType) return false
  if (filters.columnGrid && record.columnGrid !== filters.columnGrid) return false
  if (filters.hasBasement && record.hasBasement !== filters.hasBasement) return false
  if (!inRange(record.totalArea, filters.totalAreaMin, filters.totalAreaMax)) return false
  if (!inRange(record.totalCost, filters.totalCostMin, filters.totalCostMax)) return false
  if (!inRange(record.costIndex, filters.costIndexMin, filters.costIndexMax)) return false
  if (!inRange(record.floorCount, filters.floorCountMin, filters.floorCountMax)) return false
  if (!inRange(record.planningHeight, filters.planningHeightMin, filters.planningHeightMax)) return false
  if (!inRange(record.floorHeight, filters.floorHeightMin, filters.floorHeightMax)) return false
  return true
}
