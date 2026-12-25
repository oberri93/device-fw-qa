# Requirements-to-Test Traceability

**Phase:** 3
**Milestone:** M3.3
**Status:** Draft
**Requirements baseline:** [SPEC.md](SPEC.md)
**Test design:** [TEST-DESIGN.md](TEST-DESIGN.md)
## 1. Functional Requirements
| Requirement | Test case | Existing verification |
|---|---|---|
| FR-01 | TC-FR-001 | Verified |
| FR-02 | TC-FR-002 | Verified |
| FR-03 | TC-FR-004 | Verified |
| FR-04 | TC-FR-005 | Verified |
| FR-05 | TC-FR-001, TC-FR-002 | Verified |
| FR-06 | TC-FR-001, TC-FR-002 | Verified |
| FR-07 | TC-FR-001, TC-FR-002 | Verified |
| FR-08 | TC-FR-003 | Verified |
| FR-09 | TC-FR-007 | Verified |
| FR-10 | TC-FR-008 | Verified |
| FR-11 | TC-FR-009 | Verified |
| FR-12 | TC-FR-010 | Verified |
| FR-13 | TC-FR-011 | Verified |
| FR-14 | TC-FR-012 | Verified |
| FR-15 | TC-FR-013 | Verified |
| FR-16 | TC-FR-014 | Verified |
| FR-17 | TC-FR-006 | Verified |
| FR-18 | TC-FR-015 | Verified |
| FR-19 | TC-FR-016 | Verified |
| FR-20 | TC-FR-017 | Verified |
| FR-21 | TC-FR-018 | Verified |
| FR-22 | TC-FR-019 | Verified |
| FR-23 | TC-FR-020 | Verified |
| FR-24 | TC-FR-021 | Verified |
## 2. Non-Functional Requirements
| Requirement | Test case | Design status |
|---|---|---|
| NFR-01 | TC-NFR-001 | Defined |
| NFR-02 | TC-NFR-002 | Acceptance criteria pending |
| NFR-03 | TC-NFR-003 | Recovery limits pending |
| NFR-04 | TC-NFR-004 | Session criteria pending |
| NFR-05 | TC-NFR-005 | Defined |
| NFR-06 | TC-NFR-006 | Defined |
| NFR-07 | TC-NFR-007 | Defined |

NFR test cases are designed for future execution. Their mapping does not indicate that NFR verification has been completed.
## 3. CI/CD Requirements
| Requirement | Test case | Planned Phase 4 verification |
| CICD-01 | TC-CI-001 | Pipeline execution |
| CICD-02 | TC-CI-002 | Trigger behaviour review |
| CICD-03 | TC-CI-003 | Suite selection |
| CICD-04 | TC-CI-004 | Pipeline structure review |
| CICD-05 | TC-CI-005 | Build outcome handling |
| CICD-06 | TC-CI-006 | Readiness checks |
| CICD-07 | TC-CI-007 | Test isolation |
| CICD-08 | TC-CI-008 | Configuration review |
| CICD-09 | TC-CI-009 | Failure detection |
| CICD-10 | TC-CI-010 | Cleanup verification |
| CICD-11 | TC-CI-011 | Report generation |
| CICD-12 | TC-CI-012 | Evidence retention |
| CICD-13 | TC-CI-013 | Traceability review |
| CICD-14 | TC-CI-014 | Failure diagnostics |
| CICD-15 | TC-CI-015 | Build retention review |
| CICD-16 | TC-CI-016 | Secret protection review |
| CICD-17 | TC-CI-017 | Dependency scanning |
| CICD-18 | TC-CI-018 | Secret scanning |
| CICD-19 | TC-CI-019 | Static analysis review |
| CICD-20 | TC-CI-020 | Permission review |
| CICD-21 | TC-CI-021 | Reproducibility review |
| CICD-22 | TC-CI-022 | Version recording |
| CICD-23 | TC-CI-023 | Maintainability review |

CI/CD requirements are design-only at this stage. Jenkins has not been implemented or executed in this project. All corresponding verification is planned for Phase 4.
## 4. Coverage Summary
- Functional requirements: 24/24 mapped.
- Non-functional requirements: 7/7 mapped.
- CI/CD requirements: 23/23 mapped.
- Total: 54/54 mapped.
- Unmapped requirements: None.
Mapping confirms design coverage; it does not replace existing verification evidence or constitute Phase 4 automated execution.
