bun test v1.3.14 (0d9b296a)

tests/unit/omp-hooks.test.ts:
4612 | 
4613 |   test("SC-01: a successful worktree create names the session for the plan stage", async () => {
4614 |     withoutHerdr();
4615 |     const { names, result } = await host();
4616 |     expect(await result(CREATE, "/repo/.claude/worktrees/harness/FEAT-2688-auto-rename-session\n")).toBeUndefined();
4617 |     expect(names).toEqual([PLAN_LABEL]);
                         ^
error: expect(received).toEqual(expected)

- [
-   "FEAT-2688: auto rename session · plan",
- ]
+ []

- Expected  - 3
+ Received  + 1

      at <anonymous> (/private/tmp/feat2688-qa-base/tests/unit/omp-hooks.test.ts:4617:19)
(fail) session rename (FEAT-2688) > SC-01: a successful worktree create names the session for the plan stage [5.99ms]
4624 |     const { names, result } = await host();
4625 |     for (const station of ["ready", "building", "review"]) {
4626 |       for (const command of [SIGN, WRAPPED]) {
4627 |         names.length = 0;
4628 |         await result(command, RECEIPT(station));
4629 |         expect(names).toEqual([BUILD_LABEL]);
                             ^
error: expect(received).toEqual(expected)

- [
-   "FEAT-2688: auto rename session · build",
- ]
+ []

- Expected  - 3
+ Received  + 1

      at <anonymous> (/private/tmp/feat2688-qa-base/tests/unit/omp-hooks.test.ts:4629:23)
(fail) session rename (FEAT-2688) > SC-02: a signature with a RESUME line names the build stage, bare or wrapped, for every station [0.52ms]
4635 |     withoutHerdr();
4636 |     const { names, result } = await host();
4637 |     names.push("Team 3 - Autorename");
4638 |     await result(CREATE);
4639 |     await result(SIGN.replace("FEAT-2688-auto-rename-session", "BUG-2524-spend-rework-miscount"), RECEIPT("ready"));
4640 |     expect(names.slice(1)).toEqual([PLAN_LABEL, "BUG-2524: spend rework miscount · build"]);
                                  ^
error: expect(received).toEqual(expected)

- [
-   "FEAT-2688: auto rename session · plan",
-   "BUG-2524: spend rework miscount · build",
- ]
+ []

- Expected  - 4
+ Received  + 1

      at <anonymous> (/private/tmp/feat2688-qa-base/tests/unit/omp-hooks.test.ts:4640:28)
(fail) session rename (FEAT-2688) > SC-02: the last trigger wins across features and over a hand-set name [0.23ms]
4660 | 
4661 |   test("SC-04: under Herdr the tab is renamed with the label as one argument", async () => {
4662 |     withHerdr();
4663 |     const { names, result } = await host();
4664 |     expect(await result(CREATE)).toBeUndefined();
4665 |     expect(herdrArgv()).toEqual(["tab", "rename", "w7:tP", PLAN_LABEL]);
                               ^
error: expect(received).toEqual(expected)

- [
-   "tab",
-   "rename",
-   "w7:tP",
-   "FEAT-2688: auto rename session · plan",
- ]
+ []

- Expected  - 6
+ Received  + 1

      at <anonymous> (/private/tmp/feat2688-qa-base/tests/unit/omp-hooks.test.ts:4665:25)
(fail) session rename (FEAT-2688) > SC-04: under Herdr the tab is renamed with the label as one argument [0.23ms]
4670 |     withHerdr();
4671 |     delete process.env.HERDR_ENV;
4672 |     const { names, result } = await host();
4673 |     await result(CREATE);
4674 |     expect(herdrArgv()).toEqual([]);
4675 |     expect(names).toEqual([PLAN_LABEL]);
                         ^
error: expect(received).toEqual(expected)

- [
-   "FEAT-2688: auto rename session · plan",
- ]
+ []

- Expected  - 3
+ Received  + 1

      at <anonymous> (/private/tmp/feat2688-qa-base/tests/unit/omp-hooks.test.ts:4675:19)
(fail) session rename (FEAT-2688) > SC-04: without HERDR_ENV no herdr process starts [0.16ms]
4682 |       () => { withHerdr(); process.env.PATH = "/nonexistent-herdr-bin"; },
4683 |     ]) {
4684 |       arrange();
4685 |       const { names, result } = await host();
4686 |       const out = await result(CREATE, "path\n");
4687 |       expect("isError" in out).toBe(false);
                                 ^
TypeError: out is not an Object. (evaluating '"isError" in out')
      at <anonymous> (/private/tmp/feat2688-qa-base/tests/unit/omp-hooks.test.ts:4687:27)
(fail) session rename (FEAT-2688) > SC-04: a Herdr failure adds one line, never an error, and the session is still renamed [0.25ms]

 2 pass
 274 filtered out
 6 fail
 16 expect() calls
Ran 8 tests across 1 file. [75.00ms]
exit=1
