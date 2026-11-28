-- Replace every use of the small header logo; retain actual event posters.
UPDATE info_articles SET image_url = CASE WHEN image_url = 'https://csai.jbnu.ac.kr/sites/csai/images/logo.png' THEN '/api/brand/jbnu.svg' ELSE image_url END,
 content = replace(content, 'https://csai.jbnu.ac.kr/sites/csai/images/logo.png', '/api/brand/jbnu.svg')
WHERE image_url = 'https://csai.jbnu.ac.kr/sites/csai/images/logo.png' OR content LIKE '%https://csai.jbnu.ac.kr/sites/csai/images/logo.png%';
UPDATE info_articles SET image_url = CASE WHEN image_url = 'https://www.jbnu.ac.kr/resources/user/web/img/icon/icon_logo_blue.svg' THEN '/api/brand/jbnu.svg' ELSE image_url END,
 content = replace(content, 'https://www.jbnu.ac.kr/resources/user/web/img/icon/icon_logo_blue.svg', '/api/brand/jbnu.svg')
WHERE image_url = 'https://www.jbnu.ac.kr/resources/user/web/img/icon/icon_logo_blue.svg' OR content LIKE '%https://www.jbnu.ac.kr/resources/user/web/img/icon/icon_logo_blue.svg%';
