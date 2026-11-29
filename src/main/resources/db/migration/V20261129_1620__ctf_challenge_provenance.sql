ALTER TABLE education_challenges ADD COLUMN source_url varchar(500);
ALTER TABLE education_challenges ADD COLUMN source_license varchar(80);

UPDATE education_challenges
SET source_url = CASE id
    WHEN 'oss-cryptohack-origami' THEN 'https://github.com/cryptohack/ctf_archive/tree/1782ba3da4033985a6e779c40fb188c124ed63f9/NNSCTF2025_Origami'
    WHEN 'oss-lactf-bigram' THEN 'https://github.com/uclaacm/lactf-archive/tree/3379d4a7b36680764a34e7dc817cc3c94c244764/2025/crypto/bigram-times'
    WHEN 'oss-lactf-extended' THEN 'https://github.com/uclaacm/lactf-archive/tree/3379d4a7b36680764a34e7dc817cc3c94c244764/2025/misc/extended'
    WHEN 'oss-lactf-mixed-signals' THEN 'https://github.com/uclaacm/lactf-archive/tree/3379d4a7b36680764a34e7dc817cc3c94c244764/2024/misc/mixed-signals'
    WHEN 'oss-sunshine-pdf' THEN 'https://github.com/SunshineCTF/SunshineCTF-2025-Public/tree/2298771a7313a38d5bfbdca94f558b75b9eaf1ac/Forensics/Pretty-Delicious-Food'
    WHEN 'oss-sunshine-t9' THEN 'https://github.com/SunshineCTF/SunshineCTF-2025-Public/tree/2298771a7313a38d5bfbdca94f558b75b9eaf1ac/Misc/t9'
END, source_license = 'MIT'
WHERE id IN (
    'oss-cryptohack-origami', 'oss-lactf-bigram', 'oss-lactf-extended',
    'oss-lactf-mixed-signals', 'oss-sunshine-pdf', 'oss-sunshine-t9'
);
