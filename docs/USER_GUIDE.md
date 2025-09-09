# User Guide

## Getting Started

### Accessing the Application

1. **Open your web browser** and navigate to: http://localhost:5173
2. You should see the Arabic RAG interface with the title: **RAG عربي (Gemma 3 4B + Matryoshka)**

### Interface Overview

The application has three main sections:

1. **Document Upload Section** (أضف إلى الفهرس)
2. **Question Input Section** (اسأل سؤالاً)  
3. **Answer Display Section** (الإجابة)

---

## Uploading Documents

### Step 1: Select Files

1. Click the **"Choose Files"** button
2. Select one or more documents from your computer
3. Supported formats:
   - **PDF files** (.pdf) - Best for scanned legal documents
   - **Word documents** (.docx) - For modern text documents
   - **Text files** (.txt) - For plain text content

### Step 2: Upload and Index

1. After selecting files, click **"أضف إلى الفهرس"** (Add to Index)
2. Wait for the upload and processing to complete
3. You'll see a status message like: **"تمت إضافة 364 مقطع"** (364 segments added)

### What Happens During Upload

The system will:
- Extract text from your documents
- Split text into smaller, manageable chunks
- Detect legal articles (المادة patterns)
- Create searchable indexes
- Generate embeddings for semantic search

### Upload Tips

✅ **Best Practices:**
- Use high-quality PDF files with selectable text
- Ensure Arabic text is properly encoded
- Upload multiple related documents for comprehensive coverage
- Check file names are descriptive (they appear in search results)

❌ **Avoid:**
- Scanned PDFs without OCR (text extraction will be poor)
- Very large files (>50MB) - may cause timeouts
- Non-Arabic content mixed with Arabic legal text
- Corrupted or password-protected files

---

## Asking Questions

### Basic Usage

1. **Type your question** in Arabic in the text area
2. Click **"اسأل"** (Ask) button
3. **View the answer** in the response section below

### Question Types

The system specializes in several types of legal questions:

#### 1. Insurance Branches (فروع التأمين)

**Example questions:**
- `ما هي فروع التأمين؟`
- `أنواع التأمينات في القانون`
- `الفروع التي يشملها نظام الضمان الاجتماعي`

**Expected answers:** List of insurance types covered by the law

#### 2. Legal Definitions (التعريفات القانونية)

**Example questions:**
- `ما تعريف العامل؟`
- `يقصد بالمنشأة`
- `تعريف صاحب العمل`

**Expected answers:** Formal legal definitions from the documents

#### 3. Coverage Information (الفئات المشمولة)

**Example questions:**
- `من هم الأشخاص الخاضعين لأحكام القانون؟`
- `الفئات المشمولة بالضمان الاجتماعي`
- `العاملين الذين يخضعون للقانون`

**Expected answers:** Lists of people/groups covered by the law

#### 4. Deadlines and Penalties (المواعيد والغرامات)

**Example questions:**
- `ما آخر موعد لتوريد الاشتراكات؟`
- `غرامات التأخير في السداد`
- `فوائد التأخير على الاشتراكات`

**Expected answers:** Specific dates, deadlines, and penalty information

### Writing Effective Questions

#### ✅ Good Question Examples:

**Specific and Clear:**
- `ما هي شروط استحقاق تأمين الشيخوخة؟`
- `كم مدة الاشتراك المطلوبة للحصول على المعاش؟`

**Using Legal Terminology:**
- `أحكام تأمين إصابات العمل`
- `التزامات صاحب العمل في القانون`

**Asking About Articles:**
- `ماذا تنص المادة 15 من القانون؟`
- `أحكام المادة الخاصة بالعقوبات`

#### ❌ Questions to Avoid:

**Too Vague:**
- `أخبرني عن القانون` (Too broad)
- `ما هذا؟` (No context)

**Outside Document Scope:**
- Questions about laws not in your uploaded documents
- Personal legal advice requests
- Questions about current events or recent changes

**Poor Arabic Grammar:**
- Mixed Arabic-English text
- Incomplete sentences
- Heavy use of dialectal Arabic instead of formal Arabic

---

## Understanding Results

### Answer Section

**Direct Answers:**
The system provides direct answers extracted from your documents, such as:
- Lists of insurance branches
- Specific legal definitions  
- Procedural requirements
- Penalty amounts and deadlines

**No Answer Found:**
If you see: `"لا أجد نصا صريحا يجيب على السؤال ضمن المقاطع المسترجعة"`

This means:
- The information might not be in your uploaded documents
- Try rephrasing your question
- Check if you've uploaded the relevant documents
- Use different keywords or more specific terms

### Context Section (المقاطع المسترجعة)

Below each answer, you'll see supporting context from the documents:

**Format:**
```
[document_name.pdf | page_number | article_number]
[Text excerpt from the document...]
```

**Example:**
```
[قانون_الضمان_الاجتماعي.pdf | ص 5 | المادة 12]
يشمل نظام الضمان الاجتماعي الفروع التالية: أ- تأمين إصابات العمل...
```

**What This Shows:**
- **Source reliability** - You can verify answers
- **Legal authority** - Shows which article/law the answer comes from
- **Context** - Helps you understand the full legal context

---

## Advanced Features

### Multiple Document Search

The system can search across all uploaded documents simultaneously:

1. **Upload multiple related laws** (e.g., labor law, social security law)
2. **Ask comparative questions** like: `الفرق بين أحكام القانونين`
3. **Get comprehensive answers** that reference multiple sources

### Article-Specific Queries

When you ask about specific articles:
- `أحكام المادة 25`
- `ماذا تنص المادة 10؟`

The system will:
- Locate the exact article
- Provide the full text
- Show related provisions

### Legal Entity Recognition

The system understands common legal entities:
- العامل (Worker)
- صاحب العمل (Employer)  
- المنشأة (Enterprise)
- الهيئة (Authority)
- المؤسسة (Institution)

---

## Troubleshooting

### Common Issues

#### 1. Upload Problems

**Problem:** Files not uploading
**Solutions:**
- Check file format (PDF, DOCX, TXT only)
- Verify file size (under 50MB recommended)
- Try uploading one file at a time
- Check internet connection

**Problem:** "تمت إضافة 0 مقطع" (0 segments added)
**Solutions:**
- File might be corrupted or password-protected
- PDF might be scanned without text layer
- Try converting to text format first

#### 2. Search Issues

**Problem:** No answers found for valid questions
**Solutions:**
- Check if relevant documents are uploaded
- Try synonyms or alternative phrasing
- Use more specific legal terminology
- Verify question is in formal Arabic

**Problem:** Irrelevant answers
**Solutions:**
- Be more specific in your question
- Include context (e.g., "في قانون الضمان الاجتماعي")
- Use exact legal terms from the documents

#### 3. Technical Issues

**Problem:** Application not loading
**Solutions:**
- Check URL: http://localhost:5173
- Verify backend is running (http://localhost:8000/docs)
- Try refreshing the page
- Check browser console for errors

**Problem:** Slow responses
**Solutions:**
- Large knowledge base can slow responses
- Try simpler questions first
- Consider restarting the application
- Check system resources (RAM usage)

### Getting Better Results

#### 1. Question Optimization

**Before:** `العامل`
**Better:** `ما تعريف العامل في قانون الضمان الاجتماعي؟`

**Before:** `التأمينات`
**Better:** `ما هي فروع التأمين المشمولة في النظام؟`

#### 2. Document Quality

- **Use official legal documents** rather than summaries
- **Ensure complete documents** (not excerpts)
- **Upload related laws together** for comprehensive coverage
- **Verify text quality** by checking a sample upload

#### 3. Systematic Approach

1. **Start with basic questions** to test the knowledge base
2. **Build complexity gradually** with follow-up questions  
3. **Use answers to refine subsequent questions**
4. **Reference specific articles** when seeking detailed information

---

## Data Management

### Resetting the Knowledge Base

**When to reset:**
- Uploaded wrong documents
- Want to start fresh with new document set
- System behaving unexpectedly

**How to reset:**
1. Click the red **"تفريغ الفهرس"** (Empty Index) button
2. Confirm the action
3. Re-upload your documents

**⚠️ Warning:** This will delete all uploaded documents and indexes permanently.

### Managing Document Sets

**Best Practices:**
- Group related documents together
- Reset and re-upload when adding unrelated legal domains
- Keep backup copies of important documents
- Document your uploads for reference

---

## Tips for Legal Professionals

### Research Workflow

1. **Document Preparation:**
   - Gather all relevant legal texts
   - Ensure documents are complete and current
   - Organize by legal domain or subject

2. **Upload Strategy:**
   - Upload primary law first
   - Add implementing regulations
   - Include related administrative instructions

3. **Question Development:**
   - Start with broad questions for overview
   - Drill down to specific provisions
   - Cross-reference between different laws

4. **Verification:**
   - Always check source references
   - Verify article numbers and page references
   - Cross-check with original documents

### Common Legal Research Patterns

**Definitional Research:**
- Start with: `ما تعريف [المصطلح]؟`
- Follow up with: `شروط [المصطلح]`
- Then ask: `أحكام [المصطلح]`

**Procedural Research:**
- Ask: `ما هي إجراءات [العملية]؟`
- Follow: `المواعيد المطلوبة لـ [العملية]`
- Check: `عقوبات مخالفة إجراءات [العملية]`

**Comparative Analysis:**
- Query: `الفرق بين [المفهوم أ] و [المفهوم ب]`
- Then: `متى يطبق [المفهوم أ] بدلاً من [المفهوم ب]؟`

---

## Limitations and Considerations

### What the System Can Do

✅ **Strengths:**
- Extract direct information from uploaded documents
- Handle complex Arabic legal terminology
- Provide source references for verification
- Search across multiple documents simultaneously
- Understand context and legal relationships

### What the System Cannot Do

❌ **Limitations:**
- Provide legal advice or opinions
- Access information not in uploaded documents
- Interpret or analyze legal implications
- Handle real-time legal updates
- Process scanned documents without text layer

### Legal Disclaimer

**Important:** This system is a research tool only. Always:
- Verify answers with original legal sources
- Consult qualified legal professionals for advice
- Check for recent legal updates not in your documents
- Use professional judgment in applying information

---

## Support and Help

### If You Need Help

1. **Check this user guide** for common solutions
2. **Review the troubleshooting section** above
3. **Test with simple, known questions** first
4. **Verify your document uploads** are working correctly

### Reporting Issues

When reporting problems, include:
- Your question (exact text)
- Expected vs. actual results  
- Document types and names uploaded
- Any error messages displayed
- Browser and system information

Remember: This tool is designed to help you find information quickly in Arabic legal documents, but professional legal judgment is always required for interpreting and applying the law.
