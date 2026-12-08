# 🎯 Agent Development Exercises

Three progressive exercises to learn agent development!

---

## 📊 Exercise Difficulty Progression

```
Exercise 1: Guided Learning (Beginner ⭐)
   ↓
   Understand structure, fill in TODOs
   
Exercise 2: Partial Implementation (Intermediate ⭐⭐)
   ↓
   Implement missing parts, fix bugs
   
Exercise 3: Build from Scratch (Advanced ⭐⭐⭐)
   ↓
   Create a complete agent yourself!
```

---

## 🎓 Exercise 1: Guided Learning (Beginner)

**File:** `EXERCISE_1_GUIDED.md` + `exercise_1_template.py`

**What you do:**
- Follow step-by-step instructions
- Fill in marked TODOs
- Build a Task Manager Agent

**Time:** 30-45 minutes

**Learn:**
✓ Agent structure
✓ Tool definitions
✓ Execute tool function
✓ Error handling
✓ Agentic loop

**Start:**
```bash
# 1. Read the guide
cat EXERCISE_1_GUIDED.md

# 2. Open template
nano exercise_1_template.py

# 3. Fill in all ### TODO ### sections

# 4. Run your code
python exercise_1_template.py

# 5. Compare with solution
diff exercise_1_template.py solutions/exercise_1_solution.py
```

---

## 🔧 Exercise 2: Partial Implementation (Intermediate)

**File:** `EXERCISE_2_PARTIAL.md` + `exercise_2_template.py`

**What you do:**
- Implement a Recipe Finder Agent
- Some code is already written
- Complete the missing parts
- Fix bugs in existing code

**Time:** 45-60 minutes

**Learn:**
✓ Extending existing code
✓ Debugging
✓ Refining agent behavior
✓ Working with real-like scenarios

**Challenge:**
- Some functions have bugs - find and fix them!
- Complete the agentic loop
- Implement missing tool

**Start:**
```bash
# 1. Read the guide
cat EXERCISE_2_PARTIAL.md

# 2. Open template
nano exercise_2_template.py

# 3. Complete the incomplete functions

# 4. Fix any bugs

# 5. Run and test
python exercise_2_template.py

# 6. Compare with solution
diff exercise_2_template.py solutions/exercise_2_solution.py
```

---

## 🚀 Exercise 3: Build from Scratch (Advanced)

**File:** `EXERCISE_3_BLANK.md` + `exercise_3_template.py`

**What you do:**
- Create a Weather Assistant Agent
- Blank template provided
- Design and implement everything yourself
- Choose your own tools

**Time:** 1-2 hours

**Learn:**
✓ Full agent design
✓ Making architectural decisions
✓ Tool design from scratch
✓ Debugging complex systems

**Challenge:**
- No step-by-step guide
- Design is up to you
- Multiple valid solutions
- Real problem-solving

**Tools you might add:**
- `get_current_weather` - Get weather for a location
- `get_forecast` - Get 7-day forecast
- `search_weather_patterns` - Find patterns
- `suggest_outfit` - Based on weather

**Start:**
```bash
# 1. Read the requirements
cat EXERCISE_3_BLANK.md

# 2. Plan your agent (sketch it out)

# 3. Open blank template
nano exercise_3_template.py

# 4. Build it from scratch!

# 5. Test thoroughly

# 6. Compare with solution
diff exercise_3_template.py solutions/exercise_3_solution.py

# 7. Reflect: What would you do differently?
```

---

## ✅ Success Criteria for Each Exercise

### Exercise 1: Task Manager ✓
- Adds tasks with IDs
- Lists all tasks
- Marks tasks complete
- Deletes tasks
- Handles errors
- Doesn't loop infinitely

### Exercise 2: Recipe Finder ✓
- Searches for recipes
- Shows ingredients
- Filters by diet (vegetarian, vegan, etc.)
- Provides cooking tips
- Has no bugs
- Handles all error cases

### Exercise 3: Weather Assistant ✓
- Gets current weather
- Provides forecast
- Suggests outfits based on weather
- Handles location not found
- Has good error handling
- Makes logical tool choices

---

## 🐛 Debugging Tips

### My agent loops forever
```
1. Check MAX_ITERATIONS is set (should be 50)
2. Check if Claude can determine when to stop
3. Test with simpler prompts first
```

### Tool is never called
```
1. Check tool description clarity
2. Test tool directly first
3. Simplify the user request
```

### "No module named X"
```
pip install -r requirements.txt
# Or install specific: pip install anthropic
```

### "No API key"
```
export ANTHROPIC_API_KEY="sk-ant-..."
```

---

## 📚 Reference

**Learning Materials:**
- `../LEARNING_GUIDE.md` - Detailed concepts
- `../math_tutor_agent.py` - Example agent
- `../first-agent/` - Production-grade agents

**Templates:**
- `exercise_1_template.py` - Guided (fill blanks)
- `exercise_2_template.py` - Partial (complete missing)
- `exercise_3_template.py` - Blank (build from scratch)

**Solutions:**
- `solutions/exercise_1_solution.py`
- `solutions/exercise_2_solution.py`
- `solutions/exercise_3_solution.py`

---

## 🎓 Learning Path

### Recommended Order:
1. **Read** `../LEARNING_GUIDE.md` (30 min)
2. **Study** `../math_tutor_agent.py` (20 min)
3. **Do** Exercise 1 (45 min)
4. **Do** Exercise 2 (60 min)
5. **Do** Exercise 3 (120 min)
6. **Build** your own agent! (∞)

**Total Time:** ~5-6 hours to become proficient

---

## 🏆 After Completing All Exercises

You'll be able to:
✓ Design agents from scratch
✓ Create tool definitions
✓ Implement tool functions
✓ Build agentic loops
✓ Handle errors properly
✓ Debug agent behavior
✓ Create production-grade agents

---

## 💡 Next Steps After Exercises

### Build Your Own Agent:
Choose from:
- **Resume Assistant** - Analyzes and improves resumes
- **Code Reviewer** - Reviews code quality
- **Learning Tutor** - Explains any topic
- **Email Writer** - Drafts professional emails
- **Project Planner** - Breaks down projects into tasks

### Study Production Code:
- Look at `/first-agent/agents/` for real examples
- Try to understand their design choices
- Modify and experiment

### Join the Community:
- Share your agents on GitHub
- Help others learn
- Build with others

---

## 🤔 Common Questions

**Q: Can I skip to Exercise 3?**
A: Technically yes, but Exercise 1 teaches fundamentals. Recommended: do at least 1 and 2.

**Q: What if my solution looks different from the solution file?**
A: Great! Multiple valid solutions exist. If your code works, that's what matters!

**Q: Can I add extra features to the exercises?**
A: Absolutely! That's how you deepen your learning. Go beyond the requirements!

**Q: I'm stuck on Exercise 2, what do I do?**
A: 1. Re-read the guide, 2. Check solution for hints (don't peek at all), 3. Run simpler tests

---

## 📞 Getting Help

If stuck:
1. **Re-read** the relevant section in LEARNING_GUIDE.md
2. **Look at** math_tutor_agent.py for patterns
3. **Check** the solution file for hints (not full spoilers!)
4. **Simplify** your test case
5. **Print** debugging info

---

**Ready to learn? Start with Exercise 1!** 🚀

