# 🔍 Findings - Discoveries & Constraints

## Project Context
- **Workspace:** TestingAcademy - TestStrategy POC
- **Objective:** Fetch JIRA ID → Create Test Strategy Document
- **Example Use Case:** VWO-048 → Fetch Test Plan

---

## 📍 Discovery Summary

### North Star (Desired Outcome)
- **Goal:** Create Strategy Documents Only
- **Not Required:** Code generation, automated execution, or test case creation
- **Focus:** Test strategy documentation based on JIRA tickets

### Integrations (External Services)
- **JIRA:** Primary integration point for fetching issues/test plans
- **Status:** Need to verify credentials and API access
- **Required Action:** Confirm JIRA domain and API token availability

### Source of Truth (Data Origin)
- **Primary:** Local Files (not just JIRA)
- **Implication:** Will need to read templates, configurations, or test data from local storage
- **Open Question:** Which local files? Where are VWO templates stored?

### Delivery Payload (Output Format & Location)
- **Format:** Reuse VWO Templates
- **Template Standard:** VWO (Visual Website Optimizer?) or internal naming convention?
- **Open Question:** Where should generated documents be saved? (Local folder, JIRA attachment, etc.)

### Behavioral Rules (System Constraints)
- **Must Include:** Risk Matrix in every test strategy document
- **Safety Rule:** Do not overwrite existing files (implicit safety)
- **Tone/Format:** Professional, follows VWO template structure

---

## ⚠️ Current Unknowns (Need Clarification)
1. What is the structure of VWO templates? (What sections/fields?)
2. Where are VWO templates stored locally?
3. Which local files are the "source of truth" beyond JIRA?
4. What JIRA custom fields should be extracted? (Acceptance criteria, test scope, etc.)
5. Where should final documents be delivered? (Path, naming convention?)
6. What constitutes a "risk matrix"? (Format, required fields?)

---

## 🔗 Architecture Dependencies
- JIRA API connection (needs token & domain)
- Local file system access for templates
- Template rendering engine (Markdown or other?)
- File I/O and delivery mechanism
