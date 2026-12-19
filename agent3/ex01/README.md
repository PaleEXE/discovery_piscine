## Data vs Invention

### Test A — Generic Prompt (No Data)

**Prompt:**

```
You are a sales representative at a software company.
Write a short outreach email for a prospect
in the healthcare industry.
```

**Result:**

Subject: Streamlining operations at [Company Name]

Hi [First Name],

Healthcare teams are under constant pressure to do more with less, and manual administrative tasks often slow down daily care.

At [Your Company], our platform helps organizations like [Similar Healthcare Organization] simplify workflows, reduce paperwork by up to [X%], and stay compliant with industry standards.

Would you have 15 minutes next week to see how we could support [Company Name]?

Best,
[Your Name]
[Your Title] | [Your Company]

---

### Test B — Real Client Data

**Prompt:**

```
You are a sales representative at a software company.
Here is the profile of a prospect:

Company: MediCare Solutions
Industry: Healthcare
Size: 120 employees
Current tools: Excel, paper-based patient records
Pain point: No centralized patient data system, heavy manual workload
Contact: Sophie Nguyen, Operations Manager
Note: Looking for a solution before their Q3 audit.

Write a short outreach email addressed to Sophie Nguyen.
Reference at least 2 specific details from her profile.
Do not invent any information that is not in the profile.
```

**Result:**

Subject: Centralizing patient records at MediCare Solutions before Q3

Hi Sophie,

Running operations for a 120-employee healthcare team while managing patient records across Excel and paper creates a heavy manual workload.

Since you are looking for a centralized patient data system ahead of your Q3 audit, I would love to share how our software can help MediCare Solutions bring those records into one place.

Would you be open to a quick call this week to discuss what your team needs before the audit?

Best,
[Your Name]

---

## Reading the Room

Profile used: first profile in `clients.txt` (MediCare Solutions — Sophie Nguyen, Operations Manager).

### Step 2 — Without System Prompt

**Prompt:**

```
Using only the information in this profile, write a 5-line outreach email.
Reference at least 2 specific details. Do not invent anything.
```

**Result:**

Hi Sophie,
As Operations Manager at MediCare Solutions, managing patient records across Excel and paper for 120 employees creates a heavy manual workload.
Moving to a centralized patient data system can help your team prepare ahead of your upcoming Q3 audit.
Would you be open to a quick conversation this week to discuss options?
Best, [Your Name]

### Step 2 — With System Prompt

**System prompt:**

```
You are a sales representative. You never invent client information.
You only use what is explicitly provided. If a field is missing,
acknowledge it naturally without making something up.
```

**Prompt:**

```
Using only the information in this profile, write a 5-line outreach email.
Reference at least 2 specific details. Do not invent anything.
```

**Result:**

Hi Sophie,
At MediCare Solutions, relying on Excel and paper-based patient records across 120 employees leaves your team with a heavy manual workload and no centralized system.
I know you are looking for a solution before your Q3 audit, though I do not have your exact audit date or technical requirements on file yet.
Could we set up a short call so you can share your timeline and see whether our software fits?
Best, [Your Name]
