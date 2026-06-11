# Fix TypeError: 'NoneType' vs 'int' in home.html

## Approved Implementation Plan (5 Steps)

### [x] Step 1: Create safe_market_data() helper in routes.py
**Status**: ✅ COMPLETE
**Files**: routes.py
**Description**: Added safe_market_data() + updated index() route with sanitization

### [ ] Step 2: Update index() route in routes.py
**Status**: Pending  
**Files**: routes.py
**Description**: Wrap fetch_market_data() with safe_market_data() in @main.route('/')

### [ ] Step 3: Fix Jinja2 template safety in templates/home.html
**Status**: Pending
**Files**: templates/home.html  
**Description**: Replace 6+ unsafe comparisons with (coin.price_change_percentage_24h or 0) > 0 pattern

### [ ] Step 4: Apply safe_market_data() to other routes
**Status**: Pending
**Files**: routes.py (market, exchange, assets, opt routes)
**Description**: Protect all market_data usage across application

### [ ] Step 5: Test & Complete
**Status**: Pending
**Files**: All
**Description**: Test homepage, restart Flask, verify fix, attempt_completion

**Progress**: 1/5 complete | **Current Step**: 2/5

---

**Next Action**: Implement Step 1 → Update this file → Proceed to Step 2**

