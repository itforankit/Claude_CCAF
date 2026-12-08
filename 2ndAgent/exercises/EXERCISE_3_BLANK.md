# 🚀 Exercise 3: Build from Scratch - Create Your Own Weather Assistant Agent

**Difficulty:** Advanced ⭐⭐⭐

**Time:** 1-2 hours

**What You'll Learn:**
- Full agent design from scratch
- Making architectural decisions
- Designing tools that work well together
- Solving real problems

---

## 🌤️ Project: Weather Assistant Agent

Create an agent that helps users with weather-related tasks.

**Possible Features:**
- Get current weather for a location
- Get weather forecast (7-day)
- Suggest what to wear based on weather
- Compare weather between cities
- Find best days for outdoor activities

---

## 🎯 Your Task

**Complete the blank `exercise_3_template.py` file**

You have:
- Empty file with section comments
- Example mock data
- Instructions in comments

You need:
- Design your agent
- Create tool definitions
- Implement tool functions
- Build the agentic loop
- Test thoroughly

---

## 🏗️ Design Your Agent

### Step 1: Plan Your Tools

**Pick 3-4 tools** (don't do too many):

**Option 1 - Simple:**
1. `get_current_weather` - Current weather for a city
2. `get_forecast` - 7-day forecast
3. `suggest_outfit` - What to wear

**Option 2 - Complex:**
1. `get_weather` - Current weather
2. `get_forecast` - Forecast
3. `compare_cities` - Compare 2 cities
4. `find_best_weather_day` - Find best day in forecast

**Choose wisely:**
- More tools = more complexity
- Fewer tools = easier to implement
- Pick tools that work together

### Step 2: Design Mock Data

Create a mock weather database:

```python
weather_data = {
    "new_york": {
        "current": {"temp": 65, "condition": "Cloudy"},
        "forecast": [...]
    },
    # ... more cities
}
```

### Step 3: Plan the Loop

You know the pattern from Exercises 1 & 2. Sketch it:
1. Get user message
2. Call Claude
3. If end_turn → return text
4. If tool_use → execute tools
5. Loop back

---

## 📐 Structure

Your file should have:

```
1. Imports
2. Setup (client, model)
3. System prompt
4. Tool definitions
5. Mock data
6. execute_tool()
7. handle_tool_call()
8. run_weather_assistant()
9. Main entry point
```

---

## 🧪 Testing

Test your agent with:
```
1. "What's the weather in New York?"
2. "Show me the forecast for London"
3. "What should I wear tomorrow?"
4. "Is it better to visit LA or Miami?"
5. "What's the best day for a picnic?"
```

---

## ✅ Success Criteria

Your agent succeeds if:

✓ It has 3-4 well-designed tools  
✓ Tools are implemented fully  
✓ Agentic loop works  
✓ Error handling is complete  
✓ No infinite loops  
✓ Handles all test cases  
✓ Code is readable  
✓ Mock data is reasonable  

---

## 🎨 Creative Choices

No single "right" answer! Examples of valid agents:

**Minimal Agent:**
- 2 tools: get_weather, get_forecast
- Simple mock data
- Basic loop

**Feature-Rich Agent:**
- 4 tools: get_weather, forecast, compare, suggest
- Detailed mock data
- Sophisticated system prompt

**Specialized Agent:**
- Focused on one domain (outdoor activities)
- 3 tools specific to that domain
- Detailed domain knowledge in system prompt

---

## 💡 Tips

1. **Start simple**
   - Implement basic version first
   - Add features later

2. **Reuse patterns**
   - Exercises 1 & 2 show the patterns
   - Don't reinvent the wheel

3. **Mock data is important**
   - Good mock data makes testing easier
   - Create realistic scenarios

4. **Test as you go**
   - Don't wait until the end
   - Run tests after each section

5. **Write clear code**
   - Use meaningful variable names
   - Add comments where needed
   - Follow existing patterns

---

## 🤔 Design Questions to Ask Yourself

Before coding:
- What problem does my agent solve?
- What tools does it really need?
- What would a user ask it?
- How should it behave?
- What errors might happen?

---

## 📚 Reference

- Learning Guide: `../LEARNING_GUIDE.md`
- Exercise 1: `solutions/exercise_1_solution.py` ← Loop pattern
- Exercise 2: `solutions/exercise_2_solution.py` ← Error handling
- Example: `../math_tutor_agent.py` ← Real agent

---

## 🏆 Stretch Goals (If You Finish Early)

- Add a 4th tool
- Implement more cities/data
- Add logging
- Handle edge cases
- Write tests for your tools

---

## 📝 Reflection Questions

After completing:
1. What was most challenging?
2. Would you design differently next time?
3. What patterns did you reuse?
4. What would you improve?
5. What did you learn?

---

## 🎓 After This Exercise

You can now:
✓ Design agents from scratch  
✓ Create production-grade tools  
✓ Build complete agentic systems  
✓ Debug complex behavior  

**Next:** Build your own agents for real problems!

---

**Ready? Open `exercise_3_template.py` and create something awesome!** 🚀

