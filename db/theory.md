# SQL Questions

> Examples use **PostgreSQL** unless stated otherwise.

https://dssd.in/blogs/sql-interview-questions-for-freshers
## Sample Schema (used in all examples)

```sql
CREATE TABLE departments (
    id    SERIAL PRIMARY KEY,
    name  VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE employees (
    id         SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    email      VARCHAR(255) UNIQUE,
    salary     NUMERIC(10,2) CHECK (salary > 0),
    dept_id    INT REFERENCES departments(id),
    manager_id INT REFERENCES employees(id),
    created_at TIMESTAMPTZ DEFAULT now()
);
```

---

# 1. Fundamentals

## Q1. What is SQL?

**SQL (Structured Query Language)** is a **declarative** language for working with relational databases. You describe **what** you want, and the query planner decides **how** to get it.

| Term | Meaning |
|---|---|
| **RDBMS** | Software that stores data in related tables (PostgreSQL, MySQL, Oracle) |
| **Table** | Collection of rows and columns |
| **Schema** | Namespace / structure of database objects |

**Interview answer:**
> "SQL is a declarative language for relational databases: I describe the result I want, and the query planner chooses how to fetch it based on indexes and statistics."

---

## Q2. Types of SQL Commands

| Category | Full Form | Commands | Purpose |
|---|---|---|---|
| **DDL** | Data Definition | `CREATE`, `ALTER`, `DROP`, `TRUNCATE` | Define structure |
| **DML** | Data Manipulation | `INSERT`, `UPDATE`, `DELETE`, `MERGE` | Change data |
| **DQL** | Data Query | `SELECT` | Read data |
| **DCL** | Data Control | `GRANT`, `REVOKE` | Permissions |
| **TCL** | Transaction Control | `BEGIN`, `COMMIT`, `ROLLBACK`, `SAVEPOINT` | Manage transactions |

**Interview answer:**
> "SQL commands fall into DDL for structure, DML for changing data, DQL for reading, DCL for permissions and TCL for transaction control."

---

## Q3. DELETE vs TRUNCATE vs DROP

| Feature | `DELETE` | `TRUNCATE` | `DROP` |
|---|---|---|---|
| Removes | Selected rows | All rows | Table itself |
| `WHERE` | Yes | No | No |
| Speed | Slower (row by row) | Very fast | Fast |
| Row triggers | Fire | Don't fire | Don't fire |
| Identity reset | No | Only with `RESTART IDENTITY` (Postgres) | Table gone |
| Rollback | Yes | Yes in Postgres, No in MySQL | Yes in Postgres, No in MySQL |

**Interview answer:**
> "DELETE removes selected rows and can be filtered, TRUNCATE quickly empties the whole table, and DROP removes the table itself. Whether TRUNCATE and DROP can be rolled back depends on the database."

---

## Q4. Common Data Types

| Type | Use | Note |
|---|---|---|
| `INT` / `BIGINT` | Whole numbers | Use `BIGINT` for high-volume IDs |
| `NUMERIC(p,s)` | Money | Exact |
| `REAL` / `DOUBLE PRECISION` | Scientific values | Approximate, never for money |
| `VARCHAR(n)` / `TEXT` | Strings | Same performance in Postgres |
| `BOOLEAN` | True/False | |
| `DATE` / `TIMESTAMPTZ` | Date and time | Prefer `TIMESTAMPTZ` |
| `UUID` | Distributed IDs | Random UUIDs hurt index locality |
| `JSONB` | Semi-structured data | Indexable with GIN |

**Interview answer:**
> "I choose the narrowest type that safely fits the data: NUMERIC for money, TIMESTAMPTZ for time, BIGINT for high-volume IDs and JSONB only for genuinely flexible fields."

---

## Q5. What are Constraints?

Rules enforced **by the database** to protect data integrity.

| Constraint | Purpose |
|---|---|
| `PRIMARY KEY` | Unique + not null identifier |
| `FOREIGN KEY` | Value must exist in referenced table |
| `UNIQUE` | No duplicates |
| `NOT NULL` | Value required |
| `CHECK` | Custom condition |
| `DEFAULT` | Value used when none given (technically a column property) |

```sql
ALTER TABLE employees
    ADD CONSTRAINT salary_positive CHECK (salary > 0);

-- Foreign key actions
dept_id INT REFERENCES departments(id) ON DELETE SET NULL
-- Others: CASCADE, RESTRICT, NO ACTION (default)
```

**Interview answer:**
> "Constraints are integrity rules the database enforces itself, so bad data is rejected even if the application has a bug."

---

## Q6. Types of Keys

| Key | Meaning |
|---|---|
| **Super key** | Any column set that uniquely identifies a row |
| **Candidate key** | Minimal super key |
| **Primary key** | The chosen candidate key |
| **Alternate key** | Candidate keys not chosen |
| **Composite key** | Key made of multiple columns |
| **Foreign key** | References a key in another table |
| **Surrogate key** | Artificial ID (`SERIAL`, `UUID`) |
| **Natural key** | Real-world value (email, ISBN) |

**Interview answer:**
> "A candidate key is any minimal set of columns that uniquely identifies a row; I pick one as the primary key, and foreign keys reference it to link tables."

---

## Q7. Primary Key vs Unique Key

| Feature | Primary Key | Unique |
|---|---|---|
| Count per table | One | Many |
| NULL allowed | No | Yes |
| Index created | Automatically | Automatically |

> In Postgres, a `UNIQUE` column allows many NULLs (PG15+ offers `NULLS NOT DISTINCT`).

**Interview answer:**
> "A table has only one primary key and it cannot be NULL, while it can have several unique constraints that allow NULLs. Both are backed by indexes."

---

## Q8. CRUD Operations

```sql
-- Create
INSERT INTO employees (name, email, salary, dept_id)
VALUES ('Asha', 'asha@x.com', 90000, 1)
RETURNING id;

-- Read
SELECT name, salary FROM employees WHERE dept_id = 1;

-- Update
UPDATE employees SET salary = salary * 1.10 WHERE dept_id = 1;

-- Delete
DELETE FROM employees WHERE id = 10;

-- Upsert
INSERT INTO employees (name, email, salary)
VALUES ('Asha', 'asha@x.com', 95000)
ON CONFLICT (email)
DO UPDATE SET salary = EXCLUDED.salary;
```

> Always run a `SELECT` with the same `WHERE` before a risky `UPDATE` or `DELETE`.

**Interview answer:**
> "CRUD maps to INSERT, SELECT, UPDATE and DELETE; for insert-or-update in Postgres I use ON CONFLICT, which handles it atomically."

---

## Q9. Logical Order of Query Execution

| Step | Clause | What happens |
|---|---|---|
| 1 | `FROM` / `JOIN` | Build the row set |
| 2 | `WHERE` | Filter rows |
| 3 | `GROUP BY` | Form groups |
| 4 | `HAVING` | Filter groups |
| 5 | `SELECT` | Compute columns and window functions |
| 6 | `DISTINCT` | Remove duplicates |
| 7 | `ORDER BY` | Sort |
| 8 | `LIMIT` / `OFFSET` | Cut result |

This explains why a `SELECT` alias **cannot be used in `WHERE`** but can be used in `ORDER BY`.

**Interview answer:**
> "Logically SQL runs FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY and LIMIT, which is why a SELECT alias cannot be used in WHERE."

---

## Q10. Filtering Operators

```sql
WHERE salary BETWEEN 50000 AND 90000      -- inclusive
WHERE dept_id IN (1, 2, 3)
WHERE name LIKE 'A%'                      -- starts with A
WHERE name ILIKE '%sha%'                  -- case-insensitive (Postgres)
WHERE manager_id IS NULL
```

| Wildcard | Meaning |
|---|---|
| `%` | Zero or more characters |
| `_` | Exactly one character |

**Interview answer:**
> "I filter with comparison, BETWEEN, IN, LIKE and IS NULL, and I avoid patterns such as a leading wildcard that stop a normal B-tree index from helping."

---

## Q11. How Does NULL Work?

NULL means **unknown**. SQL uses three-valued logic: `TRUE`, `FALSE`, `UNKNOWN`.

```sql
NULL = NULL        -- UNKNOWN, not TRUE
salary = NULL      -- ❌ never matches
salary IS NULL     -- ✅
```

| Function | Use |
|---|---|
| `COALESCE(a, b, 0)` | First non-null value |
| `NULLIF(a, b)` | NULL if equal (avoids divide by zero) |
| `IS DISTINCT FROM` | NULL-safe comparison |

**Trap:**

```sql
-- Returns NOTHING if any manager_id is NULL
SELECT * FROM employees
WHERE id NOT IN (SELECT manager_id FROM employees);

-- Safe
SELECT * FROM employees e
WHERE NOT EXISTS (SELECT 1 FROM employees m WHERE m.manager_id = e.id);
```

**Interview answer:**
> "NULL means unknown, so comparisons with it return UNKNOWN. I use IS NULL and COALESCE, and prefer NOT EXISTS over NOT IN when NULLs are possible."

---

## Q12. Aggregate Functions

| Function | NULL behavior |
|---|---|
| `COUNT(*)` | Counts all rows |
| `COUNT(col)` | Ignores NULL |
| `COUNT(DISTINCT col)` | Unique non-null values |
| `SUM`, `AVG`, `MIN`, `MAX` | Ignore NULL |

**Interview answer:**
> "Aggregates summarise many rows into one value; COUNT(*) counts every row, while COUNT(column) and the other aggregates skip NULLs."

---

## Q13. WHERE vs HAVING

| Feature | `WHERE` | `HAVING` |
|---|---|---|
| Filters | Rows | Groups |
| Runs | Before grouping | After grouping |
| Aggregates allowed | No | Yes |

```sql
SELECT dept_id, COUNT(*) AS total, AVG(salary) AS avg_salary
FROM employees
WHERE salary > 30000
GROUP BY dept_id
HAVING COUNT(*) > 5
ORDER BY avg_salary DESC;
```

**Interview answer:**
> "WHERE filters rows before grouping and HAVING filters groups after aggregation, so conditions on COUNT or SUM go in HAVING."

---

## Q14. CASE and Conditional Aggregation

```sql
SELECT name,
       CASE WHEN salary >= 100000 THEN 'High'
            WHEN salary >= 50000  THEN 'Mid'
            ELSE 'Low'
       END AS band
FROM employees;

SELECT dept_id,
       COUNT(*) FILTER (WHERE salary >= 100000) AS high,       -- Postgres
       SUM(CASE WHEN salary < 100000 THEN 1 ELSE 0 END) AS rest -- portable
FROM employees
GROUP BY dept_id;
```

**Interview answer:**
> "CASE adds conditional logic inside a query, and combined with aggregates it lets me compute several conditional counts in a single pass."

---

# 2. Joins

## Q15. What is a JOIN?

A JOIN **combines rows from two or more tables** based on a related column.

| Join | Returns |
|---|---|
| `INNER` | Only matching rows |
| `LEFT` | All left rows + matches, else NULL |
| `RIGHT` | All right rows + matches, else NULL |
| `FULL OUTER` | All rows from both sides (not in MySQL) |
| `CROSS` | Cartesian product |
| `SELF` | Table joined with itself |

**Interview answer:**
> "A join combines rows from tables on a related condition, and the join type decides what happens to rows without a match."

---

## Q16. Join Examples

```sql
-- INNER: employees that have a department
SELECT e.name, d.name AS department
FROM employees e
INNER JOIN departments d ON d.id = e.dept_id;

-- LEFT: all employees, even without department
SELECT e.name, d.name
FROM employees e
LEFT JOIN departments d ON d.id = e.dept_id;

-- RIGHT: all departments, even empty ones
SELECT e.name, d.name
FROM employees e
RIGHT JOIN departments d ON d.id = e.dept_id;

-- FULL: everything from both
SELECT e.name, d.name
FROM employees e
FULL OUTER JOIN departments d ON d.id = e.dept_id;

-- CROSS: every combination
SELECT e.name, d.name FROM employees e CROSS JOIN departments d;

-- SELF: employee with manager
SELECT e.name AS employee, m.name AS manager
FROM employees e
LEFT JOIN employees m ON m.id = e.manager_id;
```

**Interview answer:**
> "INNER returns only matches, LEFT and RIGHT keep all rows from one side, FULL keeps both, CROSS gives every combination and a self join relates rows within one table."

---

## Q17. ON vs WHERE in LEFT JOIN

```sql
-- Keeps all departments
SELECT d.name, e.name
FROM departments d
LEFT JOIN employees e ON e.dept_id = d.id AND e.salary > 50000;

-- Silently becomes an INNER JOIN
SELECT d.name, e.name
FROM departments d
LEFT JOIN employees e ON e.dept_id = d.id
WHERE e.salary > 50000;
```

> Filter on the right table goes in `ON` if you want to keep unmatched left rows.

**Interview answer:**
> "In a LEFT JOIN, a right-table condition in ON keeps unmatched left rows, but the same condition in WHERE removes them and effectively makes it an INNER JOIN."

---

## Q18. Semi Join and Anti Join

```sql
-- Semi join: departments that have employees (no duplicates)
SELECT * FROM departments d
WHERE EXISTS (SELECT 1 FROM employees e WHERE e.dept_id = d.id);

-- Anti join: departments with no employees
SELECT d.* FROM departments d
LEFT JOIN employees e ON e.dept_id = d.id
WHERE e.id IS NULL;
```

**Interview answer:**
> "A semi join checks that a match exists using EXISTS, and an anti join finds rows with no match using NOT EXISTS or LEFT JOIN with IS NULL."

---

## Q19. Join Algorithms (How DB Executes Joins)

| Algorithm | How it works | Best for |
|---|---|---|
| **Nested Loop** | For each outer row, look up inner | Small outer set + indexed inner |
| **Hash Join** | Build hash table on smaller input, probe with other | Large, unsorted, equality joins |
| **Merge Join** | Walk two sorted inputs together | Large inputs already sorted |

The planner chooses based on **table statistics**.

**Interview answer:**
> "The planner picks nested loop for small inputs with an indexed inner side, hash join for large equality joins and merge join for inputs that are already sorted."

---

## Q20. Common Join Problem: Row Multiplication

Joining two one-to-many tables multiplies rows and **inflates SUM/COUNT**.

```sql
-- Fix: aggregate first, then join
SELECT d.name, s.total_salary
FROM departments d
JOIN (
    SELECT dept_id, SUM(salary) AS total_salary
    FROM employees
    GROUP BY dept_id
) s ON s.dept_id = d.id;
```

**Interview answer:**
> "Joining two one-to-many relations multiplies rows and inflates totals, so I aggregate each side first and then join."

---

# 3. Subqueries, CTEs, Set Operations

## Q21. Types of Subqueries

```sql
-- Scalar (one value)
SELECT * FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees);

-- Multi-row
SELECT * FROM employees
WHERE dept_id IN (SELECT id FROM departments WHERE name LIKE 'Eng%');

-- Correlated (refers to outer row)
SELECT * FROM employees e
WHERE salary > (SELECT AVG(salary) FROM employees WHERE dept_id = e.dept_id);

-- Derived table (in FROM)
SELECT * FROM (SELECT dept_id, COUNT(*) AS c FROM employees GROUP BY dept_id) t
WHERE t.c > 5;
```

**Interview answer:**
> "A subquery is a query nested in another; it can be scalar, multi-row, correlated or a derived table. Correlated ones depend on the outer row, so I check their plan."

---

## Q22. IN vs EXISTS

| Feature | `IN` | `EXISTS` |
|---|---|---|
| Checks | Value in a list | Whether any row exists |
| NULL safety | `NOT IN` is risky | `NOT EXISTS` is safe |
| Performance | Modern planners often treat both the same | Stops at first match |

**Interview answer:**
> "IN compares against a set of values and EXISTS checks for at least one row. Performance is often the same, but NOT EXISTS is safer with NULLs."

---

## Q23. What is a CTE?

A **Common Table Expression** is a named temporary result that exists for one query. It improves readability.

```sql
WITH dept_avg AS (
    SELECT dept_id, AVG(salary) AS avg_salary
    FROM employees
    GROUP BY dept_id
)
SELECT e.name, e.salary, a.avg_salary
FROM employees e
JOIN dept_avg a USING (dept_id)
WHERE e.salary > a.avg_salary;
```

> Postgres 12+ can inline a CTE used once. Force behavior with `MATERIALIZED` / `NOT MATERIALIZED`.

**Interview answer:**
> "A CTE is a named result scoped to one query, which I use to break complex logic into readable steps."

---

## Q24. Recursive CTE

Used for **hierarchies**: org charts, category trees, graphs.

```sql
WITH RECURSIVE org AS (
    -- base case
    SELECT id, name, manager_id, 1 AS level
    FROM employees
    WHERE manager_id IS NULL

    UNION ALL

    -- recursive case
    SELECT e.id, e.name, e.manager_id, o.level + 1
    FROM employees e
    JOIN org o ON e.manager_id = o.id
)
SELECT * FROM org ORDER BY level;
```

**Interview answer:**
> "A recursive CTE has a base query and a recursive query joined by UNION ALL, and I use it for hierarchies such as org charts."

---

## Q25. CTE vs Subquery vs Temp Table vs View

| | CTE | Subquery | Temp Table | View |
|---|---|---|---|---|
| Lifetime | One query | One query | Session | Permanent |
| Reusable | Within query | No | Within session | Everywhere |
| Indexable | No | No | Yes | No |
| Stores data | No (unless materialized) | No | Yes | No |

**Interview answer:**
> "CTEs and subqueries live for one query, temp tables live for the session and can be indexed, and views are saved queries that persist."

---

## Q26. Set Operations

| Operator | Result |
|---|---|
| `UNION` | Combined, duplicates removed |
| `UNION ALL` | Combined, duplicates kept (faster) |
| `INTERSECT` | Common rows |
| `EXCEPT` | In first but not in second (`MINUS` in Oracle) |

Both queries need the **same number of columns with compatible types**.

**Interview answer:**
> "UNION removes duplicates at extra cost, UNION ALL keeps them, INTERSECT returns common rows and EXCEPT returns rows only in the first query."

---

# 4. Window Functions

## Q27. What are Window Functions?

They calculate across related rows **without collapsing them** (unlike `GROUP BY`).

```sql
function() OVER (PARTITION BY col ORDER BY col)
```

```sql
SELECT name, dept_id, salary,
       AVG(salary) OVER (PARTITION BY dept_id) AS dept_avg
FROM employees;
```

**Interview answer:**
> "A window function computes across related rows while keeping every row, unlike GROUP BY which collapses them."

---

## Q28. ROW_NUMBER vs RANK vs DENSE_RANK

For salaries `100, 90, 90, 80`:

| Function | Output | Ties |
|---|---|---|
| `ROW_NUMBER()` | 1, 2, 3, 4 | Unique numbers |
| `RANK()` | 1, 2, 2, 4 | Gaps |
| `DENSE_RANK()` | 1, 2, 2, 3 | No gaps |

**Interview answer:**
> "For ties, ROW_NUMBER still gives unique numbers, RANK leaves gaps and DENSE_RANK does not."

---

## Q29. LAG, LEAD, Running Total

```sql
SELECT order_date, amount,
       LAG(amount)  OVER (ORDER BY order_date) AS prev_amount,
       LEAD(amount) OVER (ORDER BY order_date) AS next_amount,
       SUM(amount)  OVER (ORDER BY order_date
                          ROWS UNBOUNDED PRECEDING) AS running_total,
       AVG(amount)  OVER (ORDER BY order_date
                          ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS avg_7_rows
FROM orders;
```

> With `ORDER BY`, the default frame is `RANGE`, so tied rows get the same running total. Use `ROWS` for row-by-row.

**Interview answer:**
> "LAG and LEAD read the previous and next rows, and SUM over an ordered window gives a running total without a self join."

---

# 5. Database Design

## Q30. What is Normalization?

Organizing tables to **reduce redundancy and avoid insert, update, delete anomalies**.

| Form | Rule |
|---|---|
| **1NF** | Atomic values, no repeating groups |
| **2NF** | 1NF + no partial dependency on part of a composite key |
| **3NF** | 2NF + no transitive dependency between non-key columns |
| **BCNF** | Every determinant is a candidate key |

```
Bad:  orders(order_id, customer_id, customer_city)
Good: orders(order_id, customer_id)
      customers(customer_id, city)
```

**Interview answer:**
> "Normalization organises data so each fact is stored once, which prevents update anomalies; in practice I aim for third normal form."

---

## Q31. Normalization vs Denormalization

| | Normalized | Denormalized |
|---|---|---|
| Redundancy | Low | High |
| Writes | Simpler, safer | Must update copies |
| Reads | More joins | Faster |
| Use | OLTP | Analytics, read-heavy |

**Interview answer:**
> "I normalise transactional data by default and denormalise only when a measured read problem justifies keeping duplicate copies in sync."

---

## Q32. Relationship Types

```sql
-- One-to-one:  FK + UNIQUE
-- One-to-many: FK on the "many" side
-- Many-to-many: junction table
CREATE TABLE employee_projects (
    employee_id INT REFERENCES employees(id),
    project_id  INT REFERENCES projects(id),
    PRIMARY KEY (employee_id, project_id)
);
```

**Interview answer:**
> "One-to-one uses a unique foreign key, one-to-many puts the key on the many side, and many-to-many needs a junction table."

---

## Q33. OLTP vs OLAP

| | OLTP | OLAP |
|---|---|---|
| Purpose | Transactions | Analytics |
| Queries | Short, many | Long, complex |
| Schema | Normalized | Star / snowflake |
| Storage | Row-based | Usually columnar |
| Examples | Postgres, MySQL | BigQuery, Snowflake, Redshift |

**Interview answer:**
> "OLTP handles many short transactions and OLAP handles large analytical scans, so they usually use different storage and schema designs."

---

## Q34. Views vs Materialized Views

| | View | Materialized View |
|---|---|---|
| Stores data | No | Yes |
| Freshness | Always current | Stale until refresh |
| Speed | Same as underlying query | Fast reads |

```sql
CREATE MATERIALIZED VIEW dept_stats AS
SELECT dept_id, COUNT(*) AS total FROM employees GROUP BY dept_id;

CREATE UNIQUE INDEX ON dept_stats (dept_id);
REFRESH MATERIALIZED VIEW CONCURRENTLY dept_stats;  -- needs the unique index
```

**Interview answer:**
> "A view runs its query every time, while a materialized view stores the result for fast reads and must be refreshed."

---

## Q35. Stored Procedures, Functions, Triggers

| | Function | Procedure | Trigger |
|---|---|---|---|
| Called by | `SELECT fn()` | `CALL proc()` | Automatically on events |
| Returns | Value or table | Optional output params | Trigger row |
| Transaction control | No | Yes (with limits) | No |

```sql
ALTER TABLE employees ADD COLUMN updated_at TIMESTAMPTZ;

CREATE FUNCTION set_updated_at() RETURNS trigger AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_updated
BEFORE UPDATE ON employees
FOR EACH ROW EXECUTE FUNCTION set_updated_at();
```

> Triggers are hidden logic. Use sparingly: auditing, timestamps.

**Interview answer:**
> "Functions return values inside queries, procedures are called explicitly and can manage transactions, and triggers fire automatically on data changes."

---

# 6. Indexing

## Q36. What is an Index?

A separate data structure that lets the DB **find rows without scanning the whole table**, like a book index.

**Trade-off:**

| Benefit | Cost |
|---|---|
| Faster reads, joins, sorting | Slower writes |
| Enforces uniqueness | Extra storage and maintenance |

```sql
CREATE INDEX idx_emp_dept ON employees(dept_id);
```

> Postgres does **not** auto-index foreign key columns. MySQL InnoDB does.

**Interview answer:**
> "An index is a separate structure that speeds up lookups at the cost of storage and slower writes, so I add them based on real query patterns."

---

## Q37. How Does a B-Tree Index Work?

```
              [50]
            /      \
       [20, 35]    [70, 90]
       /  |  \      /  |  \
     leaf pages (sorted, linked to each other)
```

- Balanced tree, so lookup is **O(log n)**
- Sorted leaves support `=`, `<`, `>`, `BETWEEN`, `ORDER BY`
- Default index type

**Interview answer:**
> "A B-tree is a balanced, sorted tree giving logarithmic lookups, and it supports equality, ranges and ordering."

---

## Q38. Index Types in PostgreSQL

| Type | Best for |
|---|---|
| **B-tree** | Equality and range (default) |
| **Hash** | Equality only |
| **GIN** | `JSONB`, arrays, full-text search |
| **GiST** | Geometry, ranges, nearest neighbour |
| **BRIN** | Huge naturally ordered tables (logs, timestamps) |
| **HNSW / IVFFlat** | Vector similarity (pgvector, used in RAG) |

**Interview answer:**
> "B-tree is the default; I use GIN for JSONB and full-text, BRIN for very large naturally ordered tables and HNSW or IVFFlat for vectors."

---

## Q39. Clustered vs Non-Clustered Index

| | Clustered | Non-Clustered |
|---|---|---|
| Data | Table rows stored in index order | Separate structure pointing to rows |
| Per table | One | Many |
| Lookup | Direct | May need an extra hop |

- **MySQL InnoDB:** primary key is the clustered index.
- **PostgreSQL:** tables are heaps; all indexes are secondary. `CLUSTER` reorders once only.

**Interview answer:**
> "A clustered index stores the rows in index order, as InnoDB does with the primary key; Postgres uses heap tables, so its indexes point to rows."

---

## Q40. Composite Index and Leftmost Prefix Rule

```sql
CREATE INDEX idx_dept_salary ON employees(dept_id, salary);
```

| Query filter | Uses index well? |
|---|---|
| `dept_id = 1` | ✅ |
| `dept_id = 1 AND salary > 50000` | ✅ |
| `salary > 50000` | ❌ Usually not |

> Rule of thumb: **equality columns first, then range / sort columns**.

**Interview answer:**
> "A composite index works best from its leftmost column, so I put equality columns first and range or sort columns after."

---

## Q41. Covering, Partial, and Expression Indexes

```sql
-- Covering: query answered from the index (index-only scan)
CREATE INDEX idx_cover ON employees(dept_id) INCLUDE (name, salary);

-- Partial: index only the rows you query
CREATE INDEX idx_pending ON orders(created_at) WHERE status = 'pending';

-- Expression: match a function used in WHERE
CREATE INDEX idx_lower_email ON employees(lower(email));
```

**Interview answer:**
> "A covering index answers a query without visiting the table, a partial index covers only selected rows and an expression index matches a function used in the filter."

---

## Q42. Why Is My Index Not Used?

| Reason | Bad | Fix |
|---|---|---|
| Function on column | `WHERE date(created_at) = '2026-01-01'` | `WHERE created_at >= '2026-01-01' AND created_at < '2026-01-02'` |
| Leading wildcard | `LIKE '%sha'` | Trigram GIN index (`pg_trgm`) |
| Math on column | `salary * 12 > 600000` | `salary > 50000` |
| Type mismatch | `varchar_col = 123` | Compare same types |
| Low selectivity | Most rows match | Seq scan is actually cheaper |
| Stale statistics | Bad row estimates | `ANALYZE table;` |
| Wrong column order | Skips leading column | Redesign composite index |

**Interview answer:**
> "I check EXPLAIN first: common causes are functions on the column, type mismatches, low selectivity, stale statistics or the wrong column order."

---

## Q43. When Should You NOT Index?

- Very small tables
- Write-heavy columns that are rarely queried
- Low-cardinality columns alone (boolean), unless partial index
- Duplicate or unused indexes

```sql
-- Find unused indexes
SELECT relname, indexrelname, idx_scan
FROM pg_stat_user_indexes
WHERE idx_scan = 0;

-- Create without blocking writes (cannot run inside a transaction)
CREATE INDEX CONCURRENTLY idx_name ON employees(name);
```

**Interview answer:**
> "I avoid indexes on tiny tables, rarely queried columns and duplicates, because every index slows writes."

---

# 7. Query Optimization

## Q44. How to Optimize a Slow Query?

1. **Find it**: slow query log, `pg_stat_statements`
2. **Measure it**: `EXPLAIN (ANALYZE, BUFFERS)`
3. **Find the costly step**: large scans, bad estimates, disk sorts
4. **Fix**: index, rewrite, update statistics, or change schema
5. **Verify** with production-like data volume

```sql
-- needs the pg_stat_statements extension
SELECT query, calls, mean_exec_time, total_exec_time
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 10;
```

**Interview answer:**
> "I find the slow query, run EXPLAIN ANALYZE, fix the most expensive step and verify the improvement on realistic data."

---

## Q45. EXPLAIN vs EXPLAIN ANALYZE

| | `EXPLAIN` | `EXPLAIN ANALYZE` |
|---|---|---|
| Runs query | No | **Yes** |
| Shows | Estimates | Estimates + actual time and rows |

```sql
-- Safe way to analyze a write
BEGIN;
EXPLAIN (ANALYZE, BUFFERS) DELETE FROM orders WHERE status = 'old';
ROLLBACK;
```

**Interview answer:**
> "EXPLAIN shows estimates only, while EXPLAIN ANALYZE actually runs the query, so I wrap writes in a transaction and roll back."

---

## Q46. Reading a Query Plan

```
Index Scan using idx_emp_dept on employees
  (cost=0.29..8.31 rows=1 width=40)
  (actual time=0.020..0.022 rows=1 loops=1)
```

| Node | Meaning |
|---|---|
| `Seq Scan` | Reads whole table |
| `Index Scan` | Index, then table |
| `Index Only Scan` | Index alone |
| `Bitmap Heap Scan` | Many matches, reads pages in order |
| `Sort ... external merge` | Spilled to disk, check `work_mem` or index |

**Red flags:** estimated rows far from actual, high `loops`, many `Rows Removed by Filter`.

**Interview answer:**
> "I look at scan types, the gap between estimated and actual rows, loop counts, rows removed by filters and sorts spilling to disk."

---

## Q47. Optimization Checklist

```sql
-- ❌ Fetching everything
SELECT * FROM orders;
-- ✅ Only needed columns
SELECT id, total FROM orders WHERE user_id = 5;

-- ❌ UNION when duplicates are impossible
-- ✅ UNION ALL

-- ❌ COUNT(*) > 0 to check existence
-- ✅
SELECT EXISTS (SELECT 1 FROM orders WHERE user_id = 5);

-- ❌ Row-by-row inserts
-- ✅ Batch
INSERT INTO logs (msg) VALUES ('a'), ('b'), ('c');
```

**Interview answer:**
> "I select only needed columns, use EXISTS for existence checks, prefer UNION ALL when safe and batch writes."

---

## Q48. What is the N+1 Query Problem?

One query for the list, then **one extra query per item**.

```python
# ❌ 1 + N queries
users = db.query("SELECT * FROM users")
for u in users:
    db.query("SELECT * FROM orders WHERE user_id = %s", (u.id,))

# ✅ 2 queries
ids = [u.id for u in users]
db.query("SELECT * FROM orders WHERE user_id = ANY(%s)", (ids,))
```

In SQLAlchemy use `selectinload()` or `joinedload()`.

**Interview answer:**
> "N+1 is one query for a list plus one per item; I fix it with a join or a single batched query, such as selectinload in SQLAlchemy."

---

## Q49. OFFSET vs Keyset Pagination

```sql
-- OFFSET: reads and throws away 100000 rows
SELECT * FROM orders ORDER BY id LIMIT 20 OFFSET 100000;

-- Keyset: jumps straight to position
SELECT * FROM orders WHERE id > 100000 ORDER BY id LIMIT 20;
```

| | OFFSET | Keyset |
|---|---|---|
| Deep pages | Slow | Fast |
| Jump to page N | Yes | No |
| Stable with new inserts | No | Yes |

### Cursor Pagination (API view of keyset)

The client gets an **opaque token** holding the last row's sort values and sends it back for the next page.

```sql
-- id is the tie-breaker because created_at is not unique
SELECT id, total, created_at
FROM orders
WHERE (created_at, id) < ($1, $2)   -- omit for first page
ORDER BY created_at DESC, id DESC
LIMIT 21;                           -- 1 extra row tells if a next page exists

CREATE INDEX idx_orders_cursor ON orders(created_at DESC, id DESC);
```

```python
import base64, json

def encode_cursor(created_at, id):
    return base64.urlsafe_b64encode(
        json.dumps([created_at.isoformat(), id]).encode()
    ).decode()

def decode_cursor(cursor):
    return json.loads(base64.urlsafe_b64decode(cursor))
# convert the timestamp back with datetime.fromisoformat() before querying
```

> A **database cursor** (`DECLARE ... FETCH`) is different: it streams a result set inside the database, usually within a transaction.

**Interview answer:**
> "OFFSET gets slower on deep pages, so for large or live data I use cursor pagination on an indexed, unique sort key."

---

# 8. Transactions

## Q50. What is a Transaction?

A group of operations executed as **one unit: all succeed or all fail**.

```sql
BEGIN;
UPDATE accounts SET balance = balance - 500 WHERE id = 1;
UPDATE accounts SET balance = balance + 500 WHERE id = 2;
COMMIT;        -- or ROLLBACK;
```

### Savepoint

```sql
BEGIN;
INSERT INTO orders (user_id) VALUES (1);
SAVEPOINT sp1;
INSERT INTO coupons_used VALUES (1, 'X');  -- may fail
ROLLBACK TO SAVEPOINT sp1;                 -- keeps the order
COMMIT;
```

**Interview answer:**
> "A transaction is a unit of work that commits completely or rolls back completely."

---

## Q51. ACID Properties

| Property | Meaning | How |
|---|---|---|
| **Atomicity** | All or nothing | Undo / row versions, commit record |
| **Consistency** | Constraints stay valid | Constraints, your logic |
| **Isolation** | Concurrent transactions don't corrupt each other | MVCC, locks |
| **Durability** | Committed data survives crashes | Write-Ahead Log (WAL) |

**Interview answer:**
> "ACID means atomicity, consistency, isolation and durability; Postgres relies on MVCC for isolation and the write-ahead log for durability."

---

## Q52. Concurrency Anomalies

| Anomaly | What happens |
|---|---|
| **Dirty read** | Read uncommitted data |
| **Non-repeatable read** | Same row gives different value on re-read |
| **Phantom read** | Same query returns new or missing rows |
| **Lost update** | Two writers, one overwrites the other |
| **Write skew** | Each reads a shared condition, updates different rows, rule breaks |

**Interview answer:**
> "The main anomalies are dirty, non-repeatable and phantom reads, lost updates and write skew."

---

## Q53. Isolation Levels

SQL standard:

| Level | Dirty | Non-repeatable | Phantom |
|---|---|---|---|
| Read Uncommitted | Possible | Possible | Possible |
| Read Committed | No | Possible | Possible |
| Repeatable Read | No | No | Possible |
| Serializable | No | No | No |

**Real databases differ:**

- **Postgres** default is Read Committed. Read Uncommitted behaves like Read Committed. Repeatable Read also blocks phantoms.
- **MySQL InnoDB** default is Repeatable Read.
- At **Serializable** (and Postgres Repeatable Read) your app must **retry** on serialization errors.

```sql
BEGIN ISOLATION LEVEL SERIALIZABLE;
-- work
COMMIT;
```

**Interview answer:**
> "Higher isolation prevents more anomalies but costs concurrency; Postgres defaults to Read Committed, and Serializable requires retry logic."

---

## Q54. What is MVCC?

**Multi-Version Concurrency Control**: an update creates a **new row version** and each transaction sees a consistent snapshot.

- Readers don't block writers
- Writers don't block readers
- Old versions (dead tuples) are cleaned by `VACUUM` / autovacuum in Postgres

> Long-running transactions stop cleanup and cause **table bloat**.

**Interview answer:**
> "MVCC keeps multiple row versions so readers and writers do not block each other, and vacuum removes the old versions."

---

## Q55. Locks in Databases

| Lock | Meaning |
|---|---|
| Shared row lock (`FOR SHARE`) | Others can share, not modify |
| Exclusive row lock (`FOR UPDATE`) | Others can't lock or modify |
| Table lock | Taken by DDL, e.g. many `ALTER TABLE` forms |

```sql
BEGIN;
SELECT stock FROM products WHERE id = 1 FOR UPDATE;
UPDATE products SET stock = stock - 1 WHERE id = 1;
COMMIT;

-- Job queue: workers skip rows locked by others
SELECT id FROM jobs
WHERE status = 'pending'
ORDER BY id
LIMIT 1
FOR UPDATE SKIP LOCKED;
```

**Interview answer:**
> "Writes lock rows automatically, and I use FOR UPDATE to lock before modifying or SKIP LOCKED to build a job queue."

---

## Q56. How to Prevent Lost Updates?

```sql
-- 1. Atomic update (best when possible)
UPDATE products SET stock = stock - 1 WHERE id = 1 AND stock > 0;

-- 2. Pessimistic locking: SELECT ... FOR UPDATE

-- 3. Optimistic locking with a version column
UPDATE products SET stock = 9, version = version + 1
WHERE id = 1 AND version = 4;      -- 0 rows updated means retry
```

| | Pessimistic | Optimistic |
|---|---|---|
| Assumes | Conflicts likely | Conflicts rare |
| Cost | Waiting on locks | Retries |

**Interview answer:**
> "I prefer a single atomic UPDATE; otherwise pessimistic locking when conflicts are frequent and a version column when they are rare."

---

## Q57. What is a Deadlock?

Two transactions each hold a lock the other needs.

```
T1: locks row 1 → wants row 2
T2: locks row 2 → wants row 1
```

The DB detects it and **aborts one**.

**Prevention:**
- Lock rows in a consistent order
- Keep transactions short
- No external API calls inside a transaction
- Retry the aborted transaction

**Interview answer:**
> "A deadlock is two transactions waiting on each other; the database aborts one, and I prevent it by locking in a consistent order and keeping transactions short."

---

# 9. Connection Pooling

## Q58. What is Connection Pooling?

Keeping a set of **open connections and reusing them** instead of creating one per request.

```
Without: request → TCP + TLS + auth → query → close
With:    request → borrow → query → return
```

Why it matters: each Postgres connection is a **separate backend process** that uses memory, and `max_connections` is limited (default 100).

**Interview answer:**
> "Pooling reuses open connections, which saves setup cost and caps the load on the database."

---

## Q59. SQLAlchemy Pool

```python
from sqlalchemy import create_engine, text

engine = create_engine(
    "postgresql+psycopg2://user:pass@host/db",
    pool_size=10,        # kept open
    max_overflow=20,     # extra under load
    pool_timeout=30,     # wait for a free connection (s)
    pool_recycle=1800,   # replace connections older than this (s)
    pool_pre_ping=True,  # check connection is alive
)

with engine.begin() as conn:   # commit or rollback, then return to pool
    conn.execute(text("UPDATE employees SET salary = salary WHERE id = :id"), {"id": 1})
```

**Interview answer:**
> "In SQLAlchemy I set pool size, overflow, timeout, recycle and pre-ping, and use a context manager so connections are always returned."

---

## Q60. asyncpg Pool with FastAPI

```python
from contextlib import asynccontextmanager
import asyncpg
from fastapi import FastAPI, Request

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.pool = await asyncpg.create_pool(DSN, min_size=5, max_size=20)
    yield
    await app.state.pool.close()

app = FastAPI(lifespan=lifespan)

@app.get("/employees/{emp_id}")
async def get_employee(emp_id: int, request: Request):
    async with request.app.state.pool.acquire() as conn:
        row = await conn.fetchrow("SELECT * FROM employees WHERE id = $1", emp_id)
    return dict(row) if row else None
```

**Interview answer:**
> "I create one pool at application startup, acquire a connection per unit of work and close the pool on shutdown."

---

## Q61. How to Size a Pool?

```
total connections = instances × workers × (pool_size + max_overflow)

3 pods × 4 workers × (10 + 20) = 360  → exceeds max_connections = 100
```

- Start small, then load test
- A common starting heuristic for **active** DB connections: `(cores × 2) + effective disks`
- A bigger pool is not faster; it adds contention

**Interview answer:**
> "I count connections across all pods and workers, keep the total below the database limit and tune by load testing."

---

## Q62. What is PgBouncer?

An external pooler between app and Postgres. Many client connections share few server connections.

| Mode | Server connection returned | Notes |
|---|---|---|
| Session | When client disconnects | Safest |
| Transaction | After each transaction | Most common; session state (`SET`, session advisory locks, `LISTEN`) doesn't carry over |
| Statement | After each statement | No multi-statement transactions |

> With asyncpg in transaction mode, prepared statements can break. Set `statement_cache_size=0`, or use PgBouncer 1.21+ with prepared statement support configured.

**Interview answer:**
> "PgBouncer lets many clients share few server connections; transaction mode is the most efficient but restricts session-level features."

---

## Q63. Connection Pool Exhaustion

**Symptom:** timeouts waiting for a connection.

| Cause | Fix |
|---|---|
| Connections not returned | Use `with` / `async with` |
| Slow queries | Optimize, set `statement_timeout` |
| API calls while holding a connection | Release before calling |
| `idle in transaction` | `idle_in_transaction_session_timeout` |

```sql
SELECT pid, state, now() - xact_start AS txn_age, query
FROM pg_stat_activity
WHERE state <> 'idle';
```

**Interview answer:**
> "Pool exhaustion usually means leaked connections, slow queries or long transactions, so I check pg_stat_activity and add timeouts."

---

# 10. Scaling and Security

## Q64. What is Partitioning?

Splitting one large table into smaller pieces **inside the same database**.

| Type | Split by |
|---|---|
| Range | Dates |
| List | Region, category |
| Hash | Even distribution |

```sql
CREATE TABLE events (
    id BIGINT, created_at DATE NOT NULL
) PARTITION BY RANGE (created_at);

CREATE TABLE events_2026 PARTITION OF events
FOR VALUES FROM ('2026-01-01') TO ('2027-01-01');
```

Benefits: partition pruning, cheap removal of old data.

**Interview answer:**
> "Partitioning splits a large table within one database so queries can skip partitions and old data can be dropped cheaply."

---

## Q65. Partitioning vs Sharding vs Replication

| | Partitioning | Sharding | Replication |
|---|---|---|---|
| Data | Split | Split | Copied |
| Servers | One | Many | Many |
| Solves | Large tables | Write and storage scale | Read scale, availability |
| Challenge | Choosing key | Cross-shard joins and transactions | Replication lag |

> After a write, read from the **primary** if the user must see it immediately.

**Interview answer:**
> "Partitioning splits data on one server, sharding splits it across servers and replication copies it for availability and read scale."

---

## Q66. What is SQL Injection?

User input gets executed as SQL.

```python
# ❌ Vulnerable
cursor.execute(f"SELECT * FROM users WHERE email = '{email}'")

# ✅ Parameterized
cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
```

- Parameters cannot replace table or column names: use an **allow-list**
- Give the app user **least privilege**

```sql
CREATE ROLE app_reader LOGIN PASSWORD 'change-me';
GRANT SELECT ON employees TO app_reader;
REVOKE SELECT ON employees FROM app_reader;
```

**Interview answer:**
> "SQL injection happens when input is treated as code; I prevent it with parameterized queries, allow-lists for identifiers and least privilege."

---

## Q67. Safe Schema Migrations

- Add columns as nullable first, backfill in batches, then add constraints
- Use `CREATE INDEX CONCURRENTLY`
- Set `lock_timeout` before `ALTER TABLE`
- Expand → migrate code → contract
- Version migrations with Alembic

**Interview answer:**
> "I make migrations backward compatible: expand the schema, backfill in batches, switch the code and only then remove the old parts."

---

## Q68. SQL vs NoSQL

| | SQL | NoSQL |
|---|---|---|
| Model | Tables | Document, key-value, column, graph |
| Schema | Fixed | Flexible |
| Joins | Strong | Limited |
| Scaling | Vertical + replicas, sharding is harder | Usually horizontal by design |
| Use | Payments, relational data | Caching, events, variable data |

**Interview answer:**
> "I pick SQL for related data needing strong transactions and NoSQL when the access pattern or scale suits a document or key-value model."

---

# 11. Must-Practice Interview Queries

## Q69. Second / Nth Highest Salary

```sql
SELECT DISTINCT salary
FROM (
    SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk
    FROM employees
    WHERE salary IS NOT NULL
) t
WHERE rnk = 2;     -- change to N
```

**Interview answer:**
> "I rank salaries with DENSE_RANK so ties share a position, then filter for rank N."

---

## Q70. Top 3 Earners per Department

```sql
SELECT * FROM (
    SELECT e.*, DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rnk
    FROM employees e
    WHERE salary IS NOT NULL
) t
WHERE rnk <= 3;
```

**Interview answer:**
> "I partition by department, order by salary descending and keep ranks up to three."

---

## Q71. Find Duplicates

```sql
SELECT name, COUNT(*)
FROM employees
GROUP BY name
HAVING COUNT(*) > 1;
```

**Interview answer:**
> "I group by the columns that define a duplicate and keep groups having a count above one."

---

## Q72. Delete Duplicates, Keep One

```sql
DELETE FROM employees
WHERE id IN (
    SELECT id FROM (
        SELECT id, ROW_NUMBER() OVER (PARTITION BY name ORDER BY id) AS rn
        FROM employees
    ) t
    WHERE rn > 1
);
```

**Interview answer:**
> "I number rows within each duplicate group and delete every row after the first, inside a transaction."

---

## Q73. Employees Earning More Than Their Manager

```sql
SELECT e.name
FROM employees e
JOIN employees m ON m.id = e.manager_id
WHERE e.salary > m.salary;
```

**Interview answer:**
> "I self join employees to their managers and compare the two salaries."

---

## Q74. Latest Order per User

```sql
SELECT DISTINCT ON (user_id) *        -- Postgres
FROM orders
ORDER BY user_id, created_at DESC;
```

**Interview answer:**
> "DISTINCT ON keeps the first row per user after sorting by newest; a portable version uses ROW_NUMBER."

---

## Q75. Consecutive Login Days (Gaps and Islands)

```sql
WITH d AS (
    SELECT DISTINCT user_id, login_date FROM logins
),
g AS (
    SELECT user_id, login_date,
           login_date - (ROW_NUMBER() OVER (
               PARTITION BY user_id ORDER BY login_date))::int AS grp
    FROM d
)
SELECT user_id, MIN(login_date) AS start_date,
       MAX(login_date) AS end_date, COUNT(*) AS days
FROM g
GROUP BY user_id, grp
HAVING COUNT(*) >= 3;
```

**Interview answer:**
> "Consecutive dates minus their row number give a constant, so I group on that value to find each streak."

---

## Q76. Month-over-Month Revenue Growth

Assumes `orders(id, user_id, total, status, created_at)`.

```sql
WITH m AS (
    SELECT date_trunc('month', created_at) AS month, SUM(total) AS revenue
    FROM orders
    GROUP BY 1
)
SELECT month, revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / NULLIF(LAG(revenue) OVER (ORDER BY month), 0), 2) AS growth_pct
FROM m
ORDER BY month;
```

**Interview answer:**
> "I aggregate revenue per month, use LAG for the previous row and guard the division with NULLIF. If months can be missing, I join to a generated calendar first."

---

## Q77. Pivot Rows into Columns

```sql
SELECT user_id,
       COUNT(*) FILTER (WHERE status = 'pending')   AS pending,
       COUNT(*) FILTER (WHERE status = 'paid')      AS paid,
       COUNT(*) FILTER (WHERE status = 'cancelled') AS cancelled
FROM orders
GROUP BY user_id;
```

**Interview answer:**
> "I pivot with conditional aggregation, one filtered aggregate per output column. For databases without FILTER I use SUM with CASE."

---

## Q78. 7-Day Rolling Revenue

```sql
WITH d AS (
    SELECT created_at::date AS day, SUM(total) AS revenue
    FROM orders
    GROUP BY 1
)
SELECT day, revenue,
       SUM(revenue) OVER (ORDER BY day
           RANGE BETWEEN INTERVAL '6 days' PRECEDING AND CURRENT ROW) AS rolling_7d
FROM d;
```

**Interview answer:**
> "I use a RANGE frame over calendar days rather than ROWS, so missing dates do not stretch the window."

---

## Q79. Median Salary per Department

```sql
SELECT dept_id,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY salary) AS median_salary
FROM employees
GROUP BY dept_id;
```

**Interview answer:**
> "Postgres has percentile_cont for this. Without it, I number rows per department and average the middle one or two."

---

## Q80. Sessionize User Events (30-Minute Gap)

Assumes `events(user_id, ts)`. Very common for AI and analytics products.

```sql
WITH f AS (
    SELECT user_id, ts,
           CASE WHEN ts - LAG(ts) OVER (PARTITION BY user_id ORDER BY ts)
                     <= INTERVAL '30 minutes'
                THEN 0 ELSE 1 END AS is_new
    FROM events
)
SELECT user_id, ts,
       SUM(is_new) OVER (PARTITION BY user_id ORDER BY ts) AS session_no
FROM f;
```

**Interview answer:**
> "I flag each event that starts a new session and take a running sum of the flags to number the sessions."

---

# 12. Dates, Strings, JSONB

## Q81. Date and String Functions

```sql
SELECT now(), current_date,
       date_trunc('month', now()),
       EXTRACT(YEAR FROM now()),
       now() - INTERVAL '7 days';

SELECT lower('ABC'), trim('  a '), length('abc'),
       substring('postgres' FROM 1 FOR 4),
       split_part('a@x.com', '@', 2),
       concat_ws(' ', 'Asha', 'Rao');

SELECT dept_id, string_agg(name, ', ' ORDER BY name)
FROM employees GROUP BY dept_id;
```

**Interview answer:**
> "I use date_trunc for bucketing, interval arithmetic for ranges and string_agg to combine values per group. For indexed filtering I compare ranges instead of wrapping the column in a function."

---

## Q82. Querying JSONB

```sql
CREATE TABLE docs (id SERIAL PRIMARY KEY, metadata JSONB);

SELECT metadata->>'source'            -- text
FROM docs
WHERE metadata @> '{"lang": "en"}';   -- containment

CREATE INDEX ON docs USING gin (metadata);
```

**Interview answer:**
> "JSONB suits flexible attributes such as document metadata. `->` returns JSON, `->>` returns text, and a GIN index speeds up containment queries."

---

# 13. Vector Database Concepts

## Q83. What is a Vector Database?

A database that stores **embeddings** and finds the items **most similar** to a query vector, usually with metadata filtering.

**Interview answer:**
> "A vector database stores embeddings and retrieves by similarity instead of exact match. It powers semantic search, RAG, recommendations and deduplication."

---

## Q84. What is an Embedding?

A list of numbers produced by a model, where **similar meaning gives nearby vectors**.

**Interview answer:**
> "An embedding maps text or images into a numeric space where distance reflects meaning. Queries and documents must use the same embedding model, so changing models means re-embedding everything."

---

## Q85. Similarity Metrics

| Metric | Measures | Note |
|---|---|---|
| Cosine | Angle | Common for text |
| Dot product | Angle and magnitude | Same ranking as cosine if vectors are unit length |
| Euclidean (L2) | Straight-line distance | Smaller is closer |

**Interview answer:**
> "I use the metric the embedding model was trained for. For normalized vectors, cosine, dot product and L2 give the same ranking."

---

## Q86. Exact vs Approximate Search (KNN vs ANN)

| | Exact KNN | ANN |
|---|---|---|
| Method | Compare with every vector | Search an index |
| Recall | 100% | Below 100%, tunable |
| Scale | Small or heavily filtered sets | Large sets |

**Interview answer:**
> "ANN trades a little recall for much lower latency. I measure recall@k by comparing ANN results with exact search on a sample of queries."

---

## Q87. HNSW vs IVF vs Product Quantization

| | HNSW | IVF | PQ |
|---|---|---|---|
| Idea | Layered neighbour graph | Cluster, search nearest clusters | Compress vectors into codes |
| Strength | Speed and recall | Faster build, less memory | Very low memory |
| Weakness | Memory, slow build | Needs representative data | Loses accuracy |

**Interview answer:**
> "HNSW is my default for quality and latency, IVF when build time or memory matters, and quantization at very large scale, often with re-ranking on full vectors."

---

## Q88. What is Chunking?

Splitting documents into pieces before embedding.

| Strategy | Use |
|---|---|
| Fixed size with overlap | Simple baseline |
| Recursive or structure-aware | Headings, paragraphs, code |
| Semantic | Split where topic changes |
| Parent-child | Search small chunks, return the larger section |

**Interview answer:**
> "Chunks that are too large blur meaning and too small lose context. I start with structure-aware chunks with some overlap and tune using retrieval evaluation."

---

## Q89. Metadata Filtering: Pre vs Post

| | Pre-filter | Post-filter |
|---|---|---|
| Order | Filter, then search | Search, then filter |
| Risk | Can be slow or bypass the index | Can return fewer than k |

**Interview answer:**
> "Selective filters hurt ANN, because post-filtering may leave too few results. I use native filtered search, partitioning or partial indexes, and enforce tenant and permission filters in the database query."

---

## Q90. Hybrid Search and Re-ranking

```
query → keyword search (BM25 / full-text) ─┐
      → vector search ─────────────────────┴→ fuse (RRF) → re-ranker → top k
```

**RRF score** = sum of `1 / (k + rank)` over each result list, with `k` often 60.

**Interview answer:**
> "Vector search captures meaning and keyword search catches exact terms like error codes. I merge them with Reciprocal Rank Fusion, then use a cross-encoder to re-rank a small candidate set."

---

## Q91. How to Evaluate Retrieval?

| Metric | Question |
|---|---|
| Recall@k | Did we retrieve the relevant items? |
| Precision@k | How much of the result is relevant? |
| MRR | How high is the first relevant result? |
| nDCG | Is the ordering good? |

**Interview answer:**
> "I build a labelled question set and measure retrieval separately from generation, so I know whether a bad answer came from missing context or from the model."

---

## Q92. pgvector vs Dedicated Vector DB

| | pgvector | Pinecone, Qdrant, Weaviate, Milvus |
|---|---|---|
| Strength | SQL, joins, transactions, one system | Built for large-scale vector workloads |
| Cost | Shares Postgres resources | Extra system to sync and run |

**Interview answer:**
> "I start with pgvector if Postgres already holds the data and it meets recall and latency targets. I move to a dedicated store when scale, throughput or features require it."

---

## Q93. How to Keep the Index in Sync?

**Interview answer:**
> "I store a content hash and model version per chunk, re-embed only what changed, upsert idempotently and delete chunks when the source is deleted. For a model change, I build a new column or index, backfill, evaluate and then switch."

---

# 14. pgvector

## Q94. Setup and Schema

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE chunks (
    id           BIGSERIAL PRIMARY KEY,
    tenant_id    INT  NOT NULL,
    doc_id       BIGINT NOT NULL,
    content      TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    metadata     JSONB DEFAULT '{}',
    embedding    vector(1536),
    tsv          tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED
);
```

**Interview answer:**
> "pgvector adds vector types, distance operators and ANN indexes to Postgres, so embeddings sit next to relational data."

---

## Q95. Distance Operators

| Operator | Distance | Operator class |
|---|---|---|
| `<->` | L2 | `vector_l2_ops` |
| `<=>` | Cosine distance | `vector_cosine_ops` |
| `<#>` | Negative inner product | `vector_ip_ops` |
| `<+>` | L1 | `vector_l1_ops` |

```sql
SELECT id, content, 1 - (embedding <=> $1) AS similarity
FROM chunks
WHERE tenant_id = $2
ORDER BY embedding <=> $1
LIMIT 5;
```

**Interview answer:**
> "The index is used when I order ascending by the distance operator with a LIMIT, and the operator must match the index operator class."

---

## Q96. HNSW Index

```sql
CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);   -- defaults

SET hnsw.ef_search = 100;              -- default 40
```

| Parameter | Raising it |
|---|---|
| `m` | Better recall, more memory |
| `ef_construction` | Better graph, slower build |
| `ef_search` | Better recall, slower query |

**Interview answer:**
> "I tune ef_search first because it needs no rebuild. For faster builds I raise maintenance_work_mem and parallel maintenance workers."

---

## Q97. IVFFlat Index

```sql
-- create after loading data
CREATE INDEX ON chunks USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 1000);

SET ivfflat.probes = 30;   -- default 1
```

Starting points: `lists = rows/1000` up to 1M rows, `sqrt(rows)` above; `probes = sqrt(lists)`.

**Interview answer:**
> "IVFFlat clusters vectors and searches only the nearest lists. It builds faster than HNSW, but needs data before indexing and may need rebuilding as the data shifts."

---

## Q98. Filtered Search and Iterative Scans

```sql
SET hnsw.iterative_scan = relaxed_order;   -- pgvector 0.8.0+

CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops)
WHERE tenant_id = 42;                      -- partial index
```

**Interview answer:**
> "With ANN indexes the filter is applied after candidates are found, so a selective filter can return too few rows. I use iterative scans, partial indexes or partitioning."

---

## Q99. Dimension Limits and halfvec

| Type | Max indexed dimensions |
|---|---|
| `vector` | 2,000 |
| `halfvec` | 4,000 |
| `bit` | 64,000 |

```sql
-- 3072-dimension embeddings
CREATE TABLE big_chunks (id BIGSERIAL PRIMARY KEY, embedding vector(3072));
CREATE INDEX ON big_chunks
USING hnsw ((embedding::halfvec(3072)) halfvec_cosine_ops);

SELECT id FROM big_chunks
ORDER BY embedding::halfvec(3072) <=> $1::halfvec(3072)
LIMIT 5;
```

**Interview answer:**
> "For large embeddings I index as halfvec, which uses half-precision floats, or request fewer dimensions from the model if it supports that."

---

## Q100. Hybrid Search in Postgres

```sql
WITH v AS (
    SELECT id, ROW_NUMBER() OVER (ORDER BY embedding <=> $1) AS r
    FROM chunks WHERE tenant_id = $3
    ORDER BY embedding <=> $1 LIMIT 20
),
k AS (
    SELECT id, ROW_NUMBER() OVER (ORDER BY ts_rank_cd(tsv, q) DESC) AS r
    FROM chunks, plainto_tsquery('english', $2) q
    WHERE tenant_id = $3 AND tsv @@ q
    ORDER BY r LIMIT 20
)
SELECT id,
       COALESCE(1.0 / (60 + v.r), 0) + COALESCE(1.0 / (60 + k.r), 0) AS score
FROM v FULL OUTER JOIN k USING (id)
ORDER BY score DESC
LIMIT 5;

CREATE INDEX ON chunks USING gin (tsv);
```

**Interview answer:**
> "I run vector and full-text searches separately and fuse their ranks with RRF. Postgres full-text ranking is not BM25, which I would mention if asked."

---

## Q101. Scenario: Vector Search is Slow or Inaccurate

| Symptom | Check |
|---|---|
| Slow | `EXPLAIN` shows index use, index fits in memory, `ef_search` not excessive |
| Too few rows | Filters, iterative scan |
| Wrong results | Same model, right metric, chunking, hybrid search, re-ranker |

**Interview answer:**
> "I first separate ANN loss from embedding quality by comparing with exact search. If exact search is also poor, the problem is chunking or the model, not the index."

---

### One-line to Remember
> *"Index for your query patterns, verify with EXPLAIN ANALYZE, keep transactions short, pool connections, and always parameterize."*