-- ========================================
-- 水果推荐和识别警告系统 - MySQL数据库结构
-- ========================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS fruit_system 
DEFAULT CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE fruit_system;

-- ========================================
-- 1. 病人基本信息表
-- ========================================
CREATE TABLE IF NOT EXISTS patients (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '病人ID',
    name VARCHAR(50) NOT NULL COMMENT '姓名',
    age INT NOT NULL COMMENT '年龄',
    gender ENUM('男', '女', '未知') DEFAULT '未知' COMMENT '性别',
    phone VARCHAR(20) DEFAULT '' COMMENT '联系电话',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_name (name),
    INDEX idx_age (age)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='病人基本信息表';

-- ========================================
-- 2. 疾病表
-- ========================================
CREATE TABLE IF NOT EXISTS conditions (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '疾病ID',
    condition_name VARCHAR(50) NOT NULL UNIQUE COMMENT '疾病名称',
    description TEXT COMMENT '疾病描述',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_condition_name (condition_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='疾病表';

-- ========================================
-- 3. 病人-疾病关联表
-- ========================================
CREATE TABLE IF NOT EXISTS patient_conditions (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '关联ID',
    patient_id INT NOT NULL COMMENT '病人ID',
    condition_id INT NOT NULL COMMENT '疾病ID',
    diagnosed_date DATE COMMENT '诊断日期',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (condition_id) REFERENCES conditions(id) ON DELETE CASCADE,
    UNIQUE KEY uk_patient_condition (patient_id, condition_id),
    INDEX idx_patient_id (patient_id),
    INDEX idx_condition_id (condition_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='病人-疾病关联表';

-- ========================================
-- 4. 过敏源表
-- ========================================
CREATE TABLE IF NOT EXISTS allergies (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '过敏源ID',
    allergy_name VARCHAR(50) NOT NULL UNIQUE COMMENT '过敏源名称',
    description TEXT COMMENT '过敏源描述',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_allergy_name (allergy_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='过敏源表';

-- ========================================
-- 5. 病人-过敏关联表
-- ========================================
CREATE TABLE IF NOT EXISTS patient_allergies (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '关联ID',
    patient_id INT NOT NULL COMMENT '病人ID',
    allergy_id INT NOT NULL COMMENT '过敏源ID',
    severity ENUM('轻度', '中度', '重度') DEFAULT '中度' COMMENT '过敏严重程度',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (allergy_id) REFERENCES allergies(id) ON DELETE CASCADE,
    UNIQUE KEY uk_patient_allergy (patient_id, allergy_id),
    INDEX idx_patient_id (patient_id),
    INDEX idx_allergy_id (allergy_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='病人-过敏关联表';

-- ========================================
-- 6. 饮食限制表
-- ========================================
CREATE TABLE IF NOT EXISTS restrictions (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '限制ID',
    restriction_name VARCHAR(50) NOT NULL UNIQUE COMMENT '限制名称',
    description TEXT COMMENT '限制描述',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_restriction_name (restriction_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='饮食限制表';

-- ========================================
-- 7. 病人-饮食限制关联表
-- ========================================
CREATE TABLE IF NOT EXISTS patient_restrictions (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '关联ID',
    patient_id INT NOT NULL COMMENT '病人ID',
    restriction_id INT NOT NULL COMMENT '限制ID',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (restriction_id) REFERENCES restrictions(id) ON DELETE CASCADE,
    UNIQUE KEY uk_patient_restriction (patient_id, restriction_id),
    INDEX idx_patient_id (patient_id),
    INDEX idx_restriction_id (restriction_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='病人-饮食限制关联表';

-- ========================================
-- 8. 识别记录表（可选，用于记录识别历史）
-- ========================================
CREATE TABLE IF NOT EXISTS detection_records (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '记录ID',
    patient_id INT NOT NULL COMMENT '病人ID',
    fruit_name VARCHAR(50) NOT NULL COMMENT '水果名称',
    confidence DECIMAL(5,2) COMMENT '识别置信度',
    is_safe BOOLEAN NOT NULL COMMENT '是否安全',
    detection_method ENUM('camera', 'upload', 'manual') DEFAULT 'upload' COMMENT '识别方式',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '识别时间',
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    INDEX idx_patient_id (patient_id),
    INDEX idx_fruit_name (fruit_name),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='识别记录表';

-- ========================================
-- 9. 推荐记录表（可选，用于记录推荐历史）
-- ========================================
CREATE TABLE IF NOT EXISTS recommendation_records (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '记录ID',
    patient_id INT NOT NULL COMMENT '病人ID',
    recommended_fruits TEXT COMMENT '推荐的水果（JSON格式）',
    avoid_fruits TEXT COMMENT '避免的水果（JSON格式）',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '推荐时间',
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    INDEX idx_patient_id (patient_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='推荐记录表';

-- ========================================
-- 插入示例数据
-- ========================================

-- 插入疾病数据
INSERT INTO conditions (condition_name, description) VALUES
('糖尿病', '血糖代谢异常，需要控制糖分摄入'),
('高血压', '血压持续升高，需要低钠饮食'),
('肾病', '肾功能异常，需要限制钾、磷摄入'),
('痛风', '尿酸代谢异常，需要限制高嘌呤食物'),
('心脏病', '心血管疾病，需要低脂低盐饮食');

-- 插入过敏源数据
INSERT INTO allergies (allergy_name, description) VALUES
('芒果', '芒果过敏'),
('猕猴桃', '猕猴桃过敏'),
('菠萝', '菠萝过敏'),
('草莓', '草莓过敏'),
('桃子', '桃子过敏');

-- 插入饮食限制数据
INSERT INTO restrictions (restriction_name, description) VALUES
('杨桃', '肾病患者禁食杨桃'),
('香蕉', '高钾水果，肾病患者需限制'),
('橙子', '高钾水果，肾病患者需限制'),
('西瓜', '高糖水果，糖尿病患者需限制'),
('葡萄', '高糖水果，糖尿病患者需限制');

-- 插入病人数据
INSERT INTO patients (name, age, gender, phone) VALUES
('张三', 65, '男', '13800138001'),
('李四', 58, '女', '13800138002'),
('王五', 72, '男', '13800138003'),
('赵六', 45, '女', '13800138004'),
('钱七', 68, '男', '13800138005');

-- 为张三添加疾病（糖尿病、高血压）
INSERT INTO patient_conditions (patient_id, condition_id) VALUES
(1, (SELECT id FROM conditions WHERE condition_name = '糖尿病')),
(1, (SELECT id FROM conditions WHERE condition_name = '高血压'));

-- 为张三添加过敏（芒果）
INSERT INTO patient_allergies (patient_id, allergy_id, severity) VALUES
(1, (SELECT id FROM allergies WHERE allergy_name = '芒果'), '中度');

-- 为李四添加疾病（肾病）
INSERT INTO patient_conditions (patient_id, condition_id) VALUES
(2, (SELECT id FROM conditions WHERE condition_name = '肾病'));

-- 为李四添加饮食限制（杨桃、香蕉）
INSERT INTO patient_restrictions (patient_id, restriction_id) VALUES
(2, (SELECT id FROM restrictions WHERE restriction_name = '杨桃')),
(2, (SELECT id FROM restrictions WHERE restriction_name = '香蕉'));

-- 为王五添加疾病（糖尿病）
INSERT INTO patient_conditions (patient_id, condition_id) VALUES
(3, (SELECT id FROM conditions WHERE condition_name = '糖尿病'));

-- 为王五添加过敏（猕猴桃）
INSERT INTO patient_allergies (patient_id, allergy_id, severity) VALUES
(3, (SELECT id FROM allergies WHERE allergy_name = '猕猴桃'), '轻度');

-- 为赵六添加疾病（高血压、心脏病）
INSERT INTO patient_conditions (patient_id, condition_id) VALUES
(4, (SELECT id FROM conditions WHERE condition_name = '高血压')),
(4, (SELECT id FROM conditions WHERE condition_name = '心脏病'));

-- 为钱七添加疾病（痛风）
INSERT INTO patient_conditions (patient_id, condition_id) VALUES
(5, (SELECT id FROM conditions WHERE condition_name = '痛风'));

-- ========================================
-- 查询示例
-- ========================================

-- 查询所有病人及其疾病、过敏、限制信息
SELECT 
    p.id,
    p.name,
    p.age,
    p.gender,
    p.phone,
    GROUP_CONCAT(DISTINCT c.condition_name) as conditions,
    GROUP_CONCAT(DISTINCT a.allergy_name) as allergies,
    GROUP_CONCAT(DISTINCT r.restriction_name) as restrictions
FROM patients p
LEFT JOIN patient_conditions pc ON p.id = pc.patient_id
LEFT JOIN conditions c ON pc.condition_id = c.id
LEFT JOIN patient_allergies pa ON p.id = pa.patient_id
LEFT JOIN allergies a ON pa.allergy_id = a.id
LEFT JOIN patient_restrictions pr ON p.id = pr.patient_id
LEFT JOIN restrictions r ON pr.restriction_id = r.id
GROUP BY p.id;

-- ========================================
-- 完成
-- ========================================
SELECT '✅ 数据库初始化完成！' as message;
