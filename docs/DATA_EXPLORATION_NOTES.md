# Data Discovery Summary

## Source
- **Provider:** Cricsheet.org
- **Format:** JSON (version 1.1.0)
- **Download Date:** [Your date]
- **Raw Dataset:** 4,775 T20 matches

## Filtering Process

### Stage 1: Initial Download
- Downloaded: `t20s_json.zip`
- Contains: ALL T20 matches (international + qualifiers + women's)

### Stage 2: Gender Filter
- Excluded: 1,738 women's matches
- Remaining: 3,037 men's matches

### Stage 3: Team Filter
- Target: Full Members + Top Associates (Top 20 teams)
- Excluded: 1,464 matches (regional/development teams)
- Remaining: 1,573 matches

### Stage 4: Competition Filter
- Excluded: 207 qualifier/sub-regional tournaments
- Final Dataset: 1,366 matches

## Final Dataset Characteristics

**Coverage:**
- Time Period: 2005-02-17 to 2025-11-20 (20 years)
- Match Count: 1,366 T20 Internationals
- Teams: 29 (20 core + 9 occasional World Cup opponents)

**Top 12 Teams (Full Members):**
1. Pakistan (265), India (248), New Zealand (244), West Indies (230)
2. Australia (217), England (211), South Africa (206), Sri Lanka (204)
3. Bangladesh (187), Zimbabwe (137), Ireland (103)

**Top 8 Associates:**
1. Netherlands (77), UAE (63), Scotland (53), Nepal (51)
2. Oman (50), Namibia (48), USA (39), Canada (38)

**Competition Types:**
- ICC World T20s: ~285 matches
- Bilateral Series: ~900 matches
- Tri-nation/Multi-nation: ~120 matches
- Unknown (older bilaterals): 61 matches

## Data Quality Notes

**Strengths:**
- Complete ball-by-ball data
- Consistent JSON schema (v1.1.0)
- Rich metadata (teams, venues, dates, events)
- No missing matches in scope

**Known Limitations:**
- Afghanistan matches excluded (Cricsheet policy)
- Some older series names missing ("unknown")
- Minor venue name inconsistencies

## Next Steps
- [x] Data discovery complete
- [ ] Design data architecture
- [ ] Build ingestion pipeline
- [ ] Create transformation layer