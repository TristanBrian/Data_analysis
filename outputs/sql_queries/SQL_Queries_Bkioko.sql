-- SQL_Queries_Bkioko.sql
-- NW Realite Ltd - SQL Queries for Data Analyst Assessment
-- Candidate: Bkioko


-- OCCUPANCY UNDERPERFORMERS

-- 1. Properties with occupancy below 80%
SELECT 
    p.id as property_id,
    p.name as property_name,
    ROUND(
        (COUNT(DISTINCT CASE WHEN l.valid_lease = 1 THEN u.id END) / 
         COUNT(DISTINCT u.id)) * 100, 2
    ) as occupancy_rate
FROM properties p
LEFT JOIN units u ON p.id = u.property_id
LEFT JOIN (
    SELECT unit_id,
        CASE 
            WHEN end_date < start_date THEN 0
            WHEN end_date IS NULL AND start_date <= CURDATE() THEN 1
            WHEN start_date <= end_date THEN 1
            ELSE 0
        END as valid_lease
    FROM leases
) l ON u.id = l.unit_id
GROUP BY p.id, p.name
HAVING occupancy_rate < 80
ORDER BY occupancy_rate ASC;

--------------------------------------------------------------------------------

-- ARREARS BY LOCATION

-- 2. Total arrears per location
SELECT 
    loc.name as location,
    COALESCE(SUM(l.arrears), 0) as total_arrears
FROM locations loc
LEFT JOIN properties p ON loc.id = p.location_id
LEFT JOIN units u ON p.id = u.property_id
LEFT JOIN leases l ON u.id = l.unit_id
GROUP BY loc.id, loc.name
ORDER BY total_arrears DESC;

--------------------------------------------------------------------------------

-- COLLECTION EFFICIENCY

-- 3. Top 3 properties by collection efficiency
WITH property_metrics AS (
    SELECT 
        p.id as property_id,
        p.name as property_name,
        SUM(CASE 
            WHEN l.end_date < l.start_date THEN 0
            WHEN l.end_date IS NULL AND l.start_date <= CURDATE() THEN 1
            WHEN l.start_date <= l.end_date THEN 1
            ELSE 0
        END = 1 THEN l.rent_per_month ELSE 0 END) as total_rent,
        SUM(CASE 
            WHEN l.end_date < l.start_date THEN 0
            WHEN l.end_date IS NULL AND l.start_date <= CURDATE() THEN 1
            WHEN l.start_date <= l.end_date THEN 1
            ELSE 0
        END = 1 THEN l.arrears ELSE 0 END) as total_arrears
    FROM properties p
    LEFT JOIN units u ON p.id = u.property_id
    LEFT JOIN leases l ON u.id = l.unit_id
    GROUP BY p.id, p.name
)
SELECT 
    property_id,
    property_name,
    CASE 
        WHEN total_rent = 0 THEN 0
        ELSE ROUND((1 - (total_arrears / NULLIF(total_rent, 0))) * 100, 2)
    END as collection_efficiency
FROM property_metrics
ORDER BY collection_efficiency DESC
LIMIT 3;

--------------------------------------------------------------------------------

-- INVALID LEASES

-- 4. Invalid/dirty leases (negative rent or invalid dates)
SELECT 
    l.id as lease_id,
    p.name as property_name,
    u.name as unit_name,
    t.name as tenant_name,
    CASE 
        WHEN l.rent_per_month < 0 THEN 'NEGATIVE_RENT'
        WHEN l.end_date < l.start_date THEN 'END_BEFORE_START'
        ELSE 'OTHER'
    END as reason_flag
FROM leases l
LEFT JOIN units u ON l.unit_id = u.id
LEFT JOIN properties p ON u.property_id = p.id
LEFT JOIN tenants t ON l.tenant_id = t.id
WHERE l.rent_per_month < 0 OR l.end_date < l.start_date;

--------------------------------------------------------------------------------

-- MULTI UNIT TENANTS

-- 5. Tenants with 2 or more units
SELECT 
    t.name as tenant_name,
    COUNT(DISTINCT l.unit_id) as unit_count,
    GROUP_CONCAT(DISTINCT p.name SEPARATOR ', ') as properties
FROM tenants t
JOIN leases l ON t.id = l.tenant_id
JOIN units u ON l.unit_id = u.id
JOIN properties p ON u.property_id = p.id
GROUP BY t.id, t.name
HAVING COUNT(DISTINCT l.unit_id) >= 2
ORDER BY unit_count DESC;

--------------------------------------------------------------------------------
