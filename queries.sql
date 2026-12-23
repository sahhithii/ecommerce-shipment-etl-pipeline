-- 1. Carrier SLA On-Time Performance (%)
SELECT 
    c.carrier_name,
    COUNT(f.shipment_id) AS total_shipments,
    SUM(CASE WHEN f.is_delayed = 0 AND f.status = 'Delivered' THEN 1 ELSE 0 END) AS on_time_shipments,
    ROUND(
        SUM(CASE WHEN f.is_delayed = 0 AND f.status = 'Delivered' THEN 1 ELSE 0 END) * 100.0 / COUNT(f.shipment_id), 
        2
    ) AS sla_compliance_pct
FROM fact_shipments f
LEFT JOIN dim_carriers c ON f.carrier_id = c.carrier_id
GROUP BY c.carrier_name
ORDER BY sla_compliance_pct DESC;

-- 2. Rank Routes by Average Delay Hours
SELECT 
    r.origin_city,
    r.destination_city,
    ROUND(AVG(f.delay_hours), 2) AS avg_delay_hours,
    RANK() OVER (ORDER BY AVG(f.delay_hours) DESC) AS delay_rank
FROM fact_shipments f
JOIN dim_routes r ON f.route_id = r.route_id
WHERE f.status = 'Delivered'
GROUP BY r.origin_city, r.destination_city;
