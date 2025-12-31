-- ========================================
-- 每日饮食计划与提醒 - 数据库表结构
-- ========================================

USE fruit_system;

-- ========================================
-- 1. 饮食计划表
-- ========================================
CREATE TABLE IF NOT EXISTS diet_plans (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '计划ID',
    patient_id INT NOT NULL COMMENT '病人ID',
    plan_date DATE NOT NULL COMMENT '计划日期',
    meal_time ENUM('breakfast', 'lunch', 'dinner') NOT NULL COMMENT '用餐时段',
    fruit_name VARCHAR(50) NOT NULL COMMENT '水果名称',
    amount VARCHAR(50) NOT NULL COMMENT '建议食用量',
    recommended_time TIME NOT NULL COMMENT '建议食用时间',
    nutrition_info TEXT COMMENT '营养信息（JSON格式）',
    notes TEXT COMMENT '注意事项',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    UNIQUE KEY uk_plan (patient_id, plan_date, meal_time, fruit_name),
    INDEX idx_patient_date (patient_id, plan_date),
    INDEX idx_plan_date (plan_date),
    INDEX idx_meal_time (meal_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='饮食计划表';

-- ========================================
-- 2. 提醒设置表
-- ========================================
CREATE TABLE IF NOT EXISTS reminders (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '提醒ID',
    patient_id INT NOT NULL COMMENT '病人ID',
    meal_time ENUM('breakfast', 'lunch', 'dinner') NOT NULL COMMENT '用餐时段',
    reminder_time TIME NOT NULL COMMENT '提醒时间',
    enabled BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    UNIQUE KEY uk_reminder (patient_id, meal_time),
    INDEX idx_patient_id (patient_id),
    INDEX idx_enabled (enabled)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='提醒设置表';

-- ========================================
-- 3. 摄入记录表
-- ========================================
CREATE TABLE IF NOT EXISTS intake_records (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '记录ID',
    patient_id INT NOT NULL COMMENT '病人ID',
    plan_item_id INT COMMENT '计划项ID（关联diet_plans表）',
    fruit_name VARCHAR(50) NOT NULL COMMENT '水果名称',
    amount VARCHAR(50) COMMENT '实际食用量',
    consumed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '食用时间',
    is_manual BOOLEAN DEFAULT FALSE COMMENT '是否手动添加',
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (plan_item_id) REFERENCES diet_plans(id) ON DELETE SET NULL,
    INDEX idx_patient_id (patient_id),
    INDEX idx_plan_item_id (plan_item_id),
    INDEX idx_consumed_at (consumed_at),
    INDEX idx_patient_date (patient_id, consumed_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='摄入记录表';

-- ========================================
-- 插入默认提醒设置
-- ========================================
-- 为所有现有病人创建默认提醒设置
INSERT INTO reminders (patient_id, meal_time, reminder_time, enabled)
SELECT 
    p.id,
    'breakfast',
    '08:00:00',
    TRUE
FROM patients p
WHERE NOT EXISTS (
    SELECT 1 FROM reminders r 
    WHERE r.patient_id = p.id AND r.meal_time = 'breakfast'
);

INSERT INTO reminders (patient_id, meal_time, reminder_time, enabled)
SELECT 
    p.id,
    'lunch',
    '12:00:00',
    TRUE
FROM patients p
WHERE NOT EXISTS (
    SELECT 1 FROM reminders r 
    WHERE r.patient_id = p.id AND r.meal_time = 'lunch'
);

INSERT INTO reminders (patient_id, meal_time, reminder_time, enabled)
SELECT 
    p.id,
    'dinner',
    '18:00:00',
    TRUE
FROM patients p
WHERE NOT EXISTS (
    SELECT 1 FROM reminders r 
    WHERE r.patient_id = p.id AND r.meal_time = 'dinner'
);

-- ========================================
-- 验证表创建
-- ========================================
SELECT '✅ 饮食计划表创建完成' as message;
SELECT COUNT(*) as diet_plans_count FROM diet_plans;
SELECT COUNT(*) as reminders_count FROM reminders;
SELECT COUNT(*) as intake_records_count FROM intake_records;

-- ========================================
-- 完成
-- ========================================
SELECT '✅ 每日饮食计划与提醒数据库表初始化完成！' as message;
