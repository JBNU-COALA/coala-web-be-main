UPDATE info_articles
SET image_url = 'https://csai.jbnu.ac.kr/sites/csai/images/logo.png',
    content = '![관련 공식 이미지](<https://csai.jbnu.ac.kr/sites/csai/images/logo.png>)'
        || E'\n\n'
        || content,
    updated_at = CURRENT_TIMESTAMP
WHERE source_name = '코라'
  AND category = 'NEWS'
  AND (image_url IS NULL OR BTRIM(image_url) = '')
  AND content LIKE '%[공식 원문 보기](https://csai.jbnu.ac.kr/bbs/csai/%';
