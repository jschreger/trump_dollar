# Lessons Learned

Patterns and rules to prevent repeated mistakes.

---

## Data Quality

### Verify Data File Quality Before Use
**Pattern**: Script used `factiva_articles_parsed.csv` (98.7% broken dates) instead of `factiva_parsed_v2.csv` (100% valid dates)

**Rule**: When multiple versions of a data file exist, check quality of each before hardcoding a path. Use Explore agent to audit data files.

### Check CSV Parsing Edge Cases
**Pattern**: Twitter archive CSV has commas inside tweet text, breaking naive parsing

**Rule**: Test `pd.read_csv()` on a sample first. If it fails, use manual parsing with controlled splits.

---

## Workflow

### Use Subagents for Exploration
**Pattern**: Running exploratory data analysis directly in main context clutters conversation

**Rule**: Offload data exploration, parsing debugging, and research to subagents. Keep main context clean for decisions and results.

### Plan Mode for Complex Tasks
**Pattern**: Jumped into news-tweet linking without proper planning, hit multiple issues

**Rule**: For any task with 3+ steps or multiple failure modes, enter plan mode first. Write detailed specs to reduce ambiguity.

### Verify Before Marking Complete
**Pattern**: Assumed script worked without checking output quality

**Rule**: Always run the script and inspect output before declaring success. Check row counts, sample data, and edge cases.

---

## Environment

### Python Environment Conflicts
**Pattern**: WRDS package in Anaconda, other packages in system Python

**Rule**: Use explicit Python path (`/opt/anaconda3/bin/python3`) for WRDS scripts. Document which environment each script requires.

### Environment Variables Don't Transfer
**Pattern**: API keys set in user's terminal don't carry over to Claude Code's bash subprocess

**Rule**: For scripts requiring API keys, have user run them directly in their terminal.

---

## API & External Services

### Test Before Full Run
**Pattern**: Classification costs money, WRDS queries timeout on large data

**Rule**: Always run small test (100 items) before full execution. Validate behavior and estimate costs.

### Checkpoint Long-Running Jobs
**Pattern**: Classification job interrupted, lost progress

**Rule**: Save progress every 100 items to enable resume. Store checkpoint in `temp/` directory.

### WRDS Query Strategy
**Pattern**: Full year queries timeout due to massive data volume

**Rule**: Query WRDS by specific dates, not date ranges. Use per-day tables: `taqm_YYYY.ctm_YYYYMMDD`
