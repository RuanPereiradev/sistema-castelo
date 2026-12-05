---
name: review-inserted-method-displaced-javadoc
description: Recurring diff artifact - new method inserted between a javadoc and its method steals the doc; also Boot 4 @RequestParam constraint validation facts
metadata:
  type: feedback
---
When a diff adds a method right above an existing documented one, check the hunk context: the old `/** ... */` often ends up on the new method (seen in billing-open-folios, FolioService.findOpen took the @throws of findOpenStayByReferenceCode). Also check new tests landing under a "fixtures" section divider.

Boot 4 facts confirmed there: `@Pattern` on `@RequestParam` without `@Validated` triggers built-in method validation -> HandlerMethodValidationException -> GlobalExceptionHandler -> 400 VALIDATION_FAILED. No StringTrimmerEditor/@InitBinder in the project, so `?status=` binds "" and fails @Pattern (400), not 'missing param'. `@GetMapping(params="x")` beats the param-less mapping when both params are present.

**Why:** cheap to catch, compiler won't. **How to apply:** scan hunk boundaries for orphaned docs in every review.
