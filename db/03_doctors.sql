-- Demo doctor accounts. All passwords are: clinic123
-- Only bcrypt hashes are stored (generated with the Python bcrypt library, cost 12).

INSERT INTO doctors (username, full_name, password_hash) VALUES
    ('dr.tan', 'Dr. Tan Wei Ming', '$2b$12$rBHCOH0H.BgIfMZ.gEjobOSxYEH/1nKn5cBNTxphsAGob//sb/4xC'),
    ('dr.lim', 'Dr. Lim Mei Ling', '$2b$12$CQ30Qy.ibxSNDicZb8Y9NuNWi.EeEOICUsuudUJ/1apqP3Fq0MwrO'),
    ('vinhvo', 'Dr. Vinh Vo', '$2b$12$7oAZxF29vLSWsYNOGMZAQu8kQhKgzR.vCSRyFny/glV.9QOEEKLjy');
