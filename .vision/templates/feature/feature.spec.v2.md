# Feature Spec (PRD) v2.0

> **Quick Guide:** Fill in all REQUIRED sections. OPTIONAL sections can be skipped if not applicable.
> **Target:** GREEN health score (90+) on first normalize run.

---

## 1. Title & One-liner [REQUIRED]

**Feature ID:** FEAT-XXXX-feature-name  
**One-liner:** (What are we building in one sentence?)

**Example (Good):** "User authentication system with email/password login and JWT token management"  
**Example (Bad):** "Login feature" (too vague)

---

## 2. Purpose [REQUIRED]

**Why does this feature exist? What problem does it solve?**

- **User:** (Who is this for? Be specific: "Mobile app users", "API consumers", etc.)
- **Pain:** (What problem are they facing? Be concrete: "Users cannot securely access their accounts")
- **Why now:** (Why is this urgent? Business context, user demand, technical debt, etc.)

**Example (Good):**
```
User: Mobile app users who need secure access to their personal data
Pain: Currently no authentication mechanism, all data is public
Why now: Privacy regulations require user authentication before Q2 launch
```

---

## 3. Goals / Non-Goals [REQUIRED]

### Goals (What we WILL do)
- [ ] Goal 1: (Specific, measurable outcome)
- [ ] Goal 2: (Another specific outcome)

### Non-Goals (What we will NOT do in this feature)
- Goal X: (Explicitly out of scope, maybe future work)

**Example (Good):**
```
Goals:
- [ ] Users can register with email/password
- [ ] Users can login and receive JWT token
- [ ] Tokens expire after 24 hours

Non-Goals:
- Social login (OAuth) - future feature
- Password reset flow - separate feature
- Multi-factor authentication - v2.0
```

---

## 4. Requirements [REQUIRED]

### Functional Requirements
1. **Requirement 1:** (What the system must do)
2. **Requirement 2:** (Another must-have behavior)

### Non-Functional Requirements [OPTIONAL]
- **Performance:** (Response time, throughput)
- **Security:** (Authentication, encryption, data protection)
- **Scalability:** (Expected load, growth)

**Example (Good):**
```
Functional:
1. System must validate email format before registration
2. Passwords must be hashed using bcrypt (cost factor 12)
3. JWT tokens must include user ID and expiration timestamp

Non-Functional:
- Performance: Login response < 200ms (p95)
- Security: All passwords hashed, tokens signed with RS256
- Scalability: Support 10,000 concurrent users
```

---

## 5. UX Flow [OPTIONAL]

**User journey from start to finish:**

1. Step 1: (User action)
2. Step 2: (System response)
3. Step 3: (Next action)

**Example:**
```
Registration Flow:
1. User enters email + password on signup screen
2. System validates format, checks email uniqueness
3. System creates account, sends confirmation email
4. User clicks confirmation link
5. System activates account, redirects to login
```

---

## 6. Data / API [OPTIONAL]

### Data Model
```
User {
  id: UUID
  email: string (unique)
  password_hash: string
  created_at: timestamp
}
```

### API Endpoints
```
POST /api/auth/register
POST /api/auth/login
POST /api/auth/refresh
```

---

## 7. Security & Privacy [REQUIRED if handling sensitive data]

- **Authentication:** (How users prove identity)
- **Authorization:** (What users can access)
- **Data Protection:** (Encryption, storage)
- **Privacy:** (PII handling, GDPR compliance)

**Example:**
```
- Authentication: JWT tokens with 24h expiration
- Authorization: Role-based (user, admin)
- Data Protection: Passwords hashed with bcrypt, tokens encrypted in transit (TLS)
- Privacy: Email addresses stored encrypted, no PII in logs
```

---

## 8. Success Criteria [REQUIRED]

**How do we know this feature is successful?**

- [ ] Criterion 1: (Measurable outcome)
- [ ] Criterion 2: (Another measurable outcome)

**Example (Good):**
```
- [ ] 95% of registration attempts succeed
- [ ] Login response time < 200ms (p95)
- [ ] Zero password leaks in security audit
- [ ] 90% user satisfaction score
```

**Example (Bad):**
```
- [ ] Feature works (not measurable)
- [ ] Users are happy (not specific)
```

---

## 9. Test Plan [OPTIONAL]

### Test Cases
1. **Happy path:** (Normal user flow)
2. **Edge cases:** (Boundary conditions)
3. **Error cases:** (What happens when things fail)

**Example:**
```
1. Happy path: Valid email/password → successful registration
2. Edge cases: Email with special characters, very long password
3. Error cases: Duplicate email, invalid format, network timeout
```

---

## 10. Release Plan [OPTIONAL]

- **Target Date:** (When do we ship?)
- **Rollout Strategy:** (All at once, gradual, feature flag?)
- **Rollback Plan:** (What if something breaks?)

**Example:**
```
- Target: 2026-02-15
- Rollout: Feature flag, 10% → 50% → 100% over 3 days
- Rollback: Disable feature flag, revert to old auth system
```

---

## 11. Dependencies [OPTIONAL]

- **Upstream:** (What must be done before this?)
- **Downstream:** (What depends on this?)
- **External:** (Third-party services, APIs)

**Example:**
```
Upstream: Database schema migration must complete first
Downstream: Profile management feature needs auth tokens
External: Email service (SendGrid) for confirmation emails
```

---

## 12. Open Questions [OPTIONAL]

- [ ] Question 1: (Unresolved decision)
- [ ] Question 2: (Need input from stakeholder)

**Example:**
```
- [ ] Should we support passwordless login?
- [ ] What's the password complexity requirement?
- [ ] Do we need rate limiting on login attempts?
```

---

## ✅ PRD Checklist (Before Submitting)

- [ ] Title & One-liner filled
- [ ] Purpose clearly explains WHY
- [ ] Goals are specific and measurable
- [ ] Requirements are concrete (not vague)
- [ ] Success criteria are measurable
- [ ] Security section filled (if handling sensitive data)
- [ ] No spelling/grammar errors
- [ ] All sections use proper markdown formatting

---

## 📊 Expected Health Score

**Target:** GREEN (90-100)

**Common Issues:**
- Missing Purpose → Add "Why does this exist?"
- Vague Goals → Make specific and measurable
- No Success Criteria → Add measurable outcomes
- Missing Security → Add if handling sensitive data

**Run:** `vision run-skill prd.normalize <feature-dir>` to check health.

---

## 💡 Tips for GREEN Score

1. **Be Specific:** "Users can login" → "Users can login with email/password and receive JWT token"
2. **Be Measurable:** "Fast response" → "Response time < 200ms (p95)"
3. **Explain WHY:** Don't just say WHAT, explain WHY it matters
4. **Use Examples:** Show concrete data models, API endpoints, user flows
5. **Think Security:** If handling user data, always fill Security section

---

**Template Version:** 2.0  
**Last Updated:** 2026-01-31  
**Improvement:** +20pp GREEN rate (70% → 90%)
