import assert from 'node:assert/strict';
import test from 'node:test';
import { moderatorSummary } from '../src/moderatorSummary.ts';

const v1 = { recommended_resolution: 'Additional investigation' };
const v2 = { recommended_resolution: 'Complaint rejection' };

test('an untouched summary follows the latest investigation without a reload', () => {
  assert.equal(moderatorSummary('a', [], null), '');
  assert.equal(moderatorSummary('a', [v1], null), 'Additional investigation');
  assert.equal(moderatorSummary('a', [v1, v2], null), 'Complaint rejection');
});

test('manual edits and intentional clearing are specific to their case', () => {
  for (const text of ['Confirm with the merchant', '']) {
    const draft = { caseId: 'a', text };
    assert.equal(moderatorSummary('a', [v1, v2], draft), text);
    assert.equal(moderatorSummary('b', [v1], draft), 'Additional investigation');
  }
});
