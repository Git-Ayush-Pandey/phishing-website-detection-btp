# Phishing Website Detection System

A machine learning-based **Phishing Website Detection System** developed as part of the B.Tech Project (**BTP-1**) at the **Department of Computer Science and Engineering, Indian Institute of Technology (IIT) Jammu**.

The project focuses on building a fresh, large-scale URL dataset, performing live multi-modal webpage crawling and feature engineering (84 structural/lexical/domain/protocol/brand/content features + 384-dimensional BERT text embeddings), and applying incremental feature selection to achieve high detection accuracy with minimal computational overhead.

---

## Architecture Pipeline

![Phishing Detection Pipeline](pipeline.png)

1. **URL Ingestion & Live Crawling**: Fetches webpage responses, redirect chains, HTTP security headers, HTML DOM, inline JavaScript, WHOIS records, and SSL/TLS certificates.
2. **Multi-Modal Feature Extraction**: Extracts 84 domain, lexical, brand-similarity, HTTP, HTML, JavaScript, NLP, and TLS features alongside 384-dimensional BERT page-content embeddings.
3. **Incremental Feature Selection**: Evaluates feature subsets ($k = 5$ to $50$) to eliminate redundant dimensions, reduce overfitting, and speed up inference.
4. **Classification**: Benchmarks Random Forest, XGBoost, Logistic Regression, KNN, and Naive Bayes classifiers.

---

## Model Performance & Feature Selection

![Accuracy vs Number of Features](Accuracyvsmodel.png)

Incremental feature evaluation across $k \in \{5, 10, 15, 20, 25, 30, 40, 50\}$ features shows:

- **Random Forest** achieves the highest overall accuracy (~95% at $k = 30\text{–}50$), with performance stabilizing around **25–30 features**.
- **XGBoost** closely matches Random Forest (~94.5% at $k = 30\text{–}50$).
- **Logistic Regression** peaks near ~86% at $k = 25$.
- **K-Nearest Neighbors (KNN)** stabilizes around ~83–84%.
- **Naive Bayes** peaks near ~74%.

---

## Repository Structure

```text
.
├── Accuracyvsmodel.png              # Accuracy vs. number of selected features (k) plot
├── pipeline.png                     # End-to-end phishing detection architecture diagram
├── requirements.txt                 # Python dependencies for feature extraction & merging
├── codes/
│   ├── featureSelection.py          # Multi-modal feature extractor (exported from Colab)
│   ├── mergeFeature.py              # Script to merge partitioned feature CSVs & impute -1
│   └── ppt.pdf                      # BTP-1 Final Presentation slides
├── Data/
│   ├── legit_urls.csv               # 40,783 legitimate URLs
│   ├── phishing-urls.csv            # 33,007 phishing URLs
│   ├── final_dataset.csv            # 73,790 labeled URLs (0 = legitimate, 1 = phishing)
│   └── final_merged_features.csv    # (Ignored in Git; ~543 MB) 73,790 x 472 feature matrix
└── R_Papers/
    ├── 2503.06487v1.pdf             # Mishra & Varshney (2025) - Brand Domain Identification
    ├── HTTP_header_based.pdf        # Shukla et al. (2024) - HTTP Header-Based Detection
    ├── ETASR_12487.pdf              # Gupta et al. (2026) - DAFPD Multi-Stage Framework
    └── jcp-05-00026.pdf             # Jabbar & Al-Janabi (2025) - RL/DQN Phishing Detection
```

---

## Dataset Summary

| File | Samples | Columns | Description |
| :--- | :---: | :---: | :--- |
| `Data/legit_urls.csv` | 40,783 | 1 (`URL`) | Legitimate website URLs |
| `Data/phishing-urls.csv` | 33,007 | 1 (`URL`) | Phishing website URLs |
| `Data/final_dataset.csv` | 73,790 | 2 (`URL`, `label`) | Combined dataset (`0`: 40,783 legitimate, `1`: 33,007 phishing) |
| `Data/final_merged_features.csv`* | 73,790 | 472 | 84 extracted features + 2 crawl-status cols (`fetch_failed`, `http_status`) + 384 `bert_0..383` embeddings + `URL`, `label` |

*\*Note: `Data/final_merged_features.csv` (~543 MB) is excluded via `.gitignore` because it exceeds GitHub's 100 MB per-file limit. Across the 73,790 crawled URLs in the merged feature matrix, 71,870 fetches succeeded (`fetch_failed = 0`) and 1,920 failed (`fetch_failed = 1`), with missing entries imputed as `-1`.*

---

## Extracted Feature Groups (`codes/featureSelection.py`)

1. **URL & Lexical Features (`extract_url_based_features`)**
   - `url_length`, `domain_length`, `subdomain_count`, `nb_dots`, `nb_hyphens`, `prefix_suffix_in_domain`, `digit_ratio`, `special_char_ratio`, `has_at_in_hostname`, `has_ip_address`, `domain_entropy`, `domain_token_count`, `number_of_parameters`, `avg_param_length`, `query_entropy`, `suspicious_parameter_names`, `session_token_in_url`, `keyword_in_domain`, `keyword_in_path`, `keyword_ratio`, `domain_path_mismatch`, `tld_length`, `domain_repetition`, `has_https`, `is_ip_in_url`.
2. **Brand Impersonation & Typosquatting Features (`extract_brand_features`)**
   - Leetspeak normalization (`0->o`, `1->l`, `3->e`, `5->s`, `7->t`) and similarity matching against 66 target brand and security keywords (e.g., PayPal, Visa, Google, Microsoft, Amazon, Binance).
   - `max_token_similarity`, `min_token_distance`, `brand_in_domain`, `brand_in_subdomain`, `exact_brand_match`, `typo_domain_flag`, `digit_substitution_flag`, `brand_token_count`, `brand_with_extra_tokens`, `brand_position`, `brand_token_ratio`.
3. **HTTP Redirect & Security Header Features (`extract_http_features`)**
   - `redirect_count`, `redirect_unique_domains`, `redirect_chain_length`, `final_domain_mismatch`, `http_to_https_redirect`, `has_csp`, `has_hsts`, `has_x_frame_options`, `has_x_xss_protection`, `server_type`, `response_time`, `multiple_redirect_domains`.
4. **HTML & DOM Features (`extract_html_features`)**
   - `total_forms`, `num_iframes`, `num_password_fields`, `num_hidden_inputs`, `external_link_ratio`, `form_action_domain_match`, `external_form_submission`, `form_method_post_ratio`, `text_to_html_ratio`, `favicon_external`, `mailto_present`, `right_click_disabled`, `iframe_count`, `external_script_count`.
5. **JavaScript Behavior Features (`extract_js_features`)**
   - `num_scripts`, `obfuscated_js_ratio`, `eval_usage_count`, `js_dom_manipulation_count`, `base64_encoded_scripts`, `js_redirect_count`, `js_redirect_ratio`, `suspicious_js_density`, `settimeout_usage`, `onmouseover_usage`.
6. **NLP & Textual Content Features (`extract_nlp_features`)**
   - `phishing_keyword_density`, `title_domain_similarity`, `text_length`, `avg_word_length`, `unique_word_ratio` (supplemented by 384 `bert_0`–`bert_383` content embeddings in the merged dataset).
7. **Domain / WHOIS Features (`extract_domain_dns_features`)**
   - `whois_available_flag`, `domain_age`.
8. **TLS / SSL Certificate Features (`extract_tls_features`)**
   - `self_signed_certificate`, `is_lets_encrypt`, `is_trusted_issuer`, `domain_cert_mismatch`, `san_count`.

---

## Setup & Usage

### Prerequisites

- Python 3.9+

Install the required packages:

```bash
pip install -r requirements.txt
```

### Feature Extraction (`codes/featureSelection.py`)

`codes/featureSelection.py` was exported from Google Colab (note the `!pip install ...` magic on line 10) and contains all modular feature extraction functions (`extract_*_features`). Currently, its main block runs a single-URL smoke test (`https://www.google.com/`). To use it locally:

- Import the `extract_*_features` functions into a Python script or Jupyter/Colab notebook, or remove line 10 (`!pip install ...`) before executing it as a standard `.py` script and iterating over `Data/final_dataset.csv`.

### Merging Partitioned Features (`codes/mergeFeature.py`)

If feature extraction is run in chunks producing `features_part_1.csv`, `features_part_2.csv`, etc., run:

```bash
python codes/mergeFeature.py
```

This sorts all `features_part_*.csv` files numerically, concatenates them, fills missing values with `-1`, and saves `final_merged_features.csv`.

---

## Reference Literature (`R_Papers/`)

- **Mishra, R., & Varshney, G. (2025).** *A Study of Effectiveness of Brand Domain Identification Features for Phishing Detection in 2025.* arXiv:2503.06487v1.
- **Shukla, S., Misra, M., & Varshney, G. (2024).** *HTTP header based phishing attack detection using machine learning.* Transactions on Emerging Telecommunications Technologies, 35(1), e4872.
- **Gupta, S. K., Srivastava, S., & Gandotra, V. (2026).** *DAFPD: The Dynamic and Adaptive Framework for Enhanced Phishing Detection Techniques.* Engineering, Technology & Applied Science Research, 16(1), 31028–31034.
- **Jabbar, H., & Al-Janabi, S. (2025).** *AI-Driven Phishing Detection: Enhancing Cybersecurity with Reinforcement Learning.* Journal of Cybersecurity and Privacy, 5(2), 26.

---

## Team & Supervision

- **Authors:** Yashan Garg, Ayush Pandey, Ashay Nayak, Gurala Kishore
- **Guide:** Dr. Gaurav Varshney
- **Institution:** Department of Computer Science and Engineering, IIT Jammu
