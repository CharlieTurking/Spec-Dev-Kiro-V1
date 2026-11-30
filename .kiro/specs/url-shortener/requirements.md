# Requirements Document

## Introduction

The URL Shortener is a small Python web service that runs locally (for example in WSL) and serves as a demo for spec-driven development with Kiro. It exposes a REST API to create short links, redirects short codes to their original URLs, counts clicks, and provides a simple stats page. Data is stored in SQLite. The service is built with FastAPI and served with uvicorn.

## Glossary

- **URL_Shortener**: The FastAPI web service described in this document.
- **Link**: A stored record that associates one Short_Code with one Original_URL, a creation timestamp, and a Click_Count.
- **Original_URL**: The long URL submitted by a client, which uses the http or https scheme.
- **Short_Code**: A randomly generated identifier of exactly 6 characters, each character being an uppercase letter, a lowercase letter, or a digit.
- **Click_Count**: The number of successful redirects performed for a Link.
- **Link_Store**: The SQLite database used by the URL_Shortener to persist Links.
- **Stats_Page**: An HTML page served by the URL_Shortener that lists Links with their Short_Codes, Original_URLs, and Click_Counts.
- **Collision**: The generation of a Short_Code that already exists in the Link_Store.
- **Client**: Any HTTP caller of the URL_Shortener, such as a browser or curl.

## Requirements

### Requirement 1: Create short links

**User Story:** As a client, I want to create a short link through a REST API, so that I can share a compact URL.

#### Acceptance Criteria

1. WHEN a Client sends a POST request to /api/links with a valid Original_URL, THE URL_Shortener SHALL create a Link with a newly generated Short_Code and respond with status 201.
2. WHEN the URL_Shortener creates a Link, THE URL_Shortener SHALL return a JSON body containing the Short_Code, the Original_URL, the short URL, and a Click_Count of 0.
3. WHEN the URL_Shortener creates a Link, THE URL_Shortener SHALL persist the Link in the Link_Store before sending the response.
4. WHEN a Client submits an Original_URL that already exists in the Link_Store, THE URL_Shortener SHALL create a new Link with a new Short_Code.

### Requirement 2: Validate submitted URLs

**User Story:** As a client, I want invalid URLs rejected, so that only usable links are stored.

#### Acceptance Criteria

1. IF a Client submits an Original_URL whose scheme is not http or https, THEN THE URL_Shortener SHALL respond with status 422 and create no Link.
2. IF a Client submits an Original_URL that is not a syntactically valid URL with a host, THEN THE URL_Shortener SHALL respond with status 422 and create no Link.
3. IF a Client submits a request body that lacks the Original_URL field, THEN THE URL_Shortener SHALL respond with status 422 and create no Link.
4. IF a Client submits an Original_URL longer than 2048 characters, THEN THE URL_Shortener SHALL respond with status 422 and create no Link.

### Requirement 3: Generate unique short codes

**User Story:** As a client, I want short codes to be unique and random, so that links do not overwrite each other.

#### Acceptance Criteria

1. THE URL_Shortener SHALL generate each Short_Code as 6 random characters drawn from uppercase letters, lowercase letters, and digits.
2. IF a Collision occurs while creating a Link, THEN THE URL_Shortener SHALL generate a new Short_Code and retry, up to 5 attempts in total.
3. IF all 5 attempts result in a Collision, THEN THE URL_Shortener SHALL respond with status 500 and a JSON error message, and create no Link.
4. THE Link_Store SHALL enforce uniqueness of Short_Code across all Links.

### Requirement 4: Redirect and count clicks

**User Story:** As a visitor, I want a short URL to send me to the original page, so that I can reach the destination.

#### Acceptance Criteria

1. WHEN a Client sends a GET request to /{short_code} for an existing Short_Code, THE URL_Shortener SHALL respond with status 307 and a Location header containing the Original_URL.
2. WHEN the URL_Shortener responds with a redirect for a Link, THE URL_Shortener SHALL increase the Click_Count of that Link by 1.
3. IF a Client sends a GET request to /{short_code} for a Short_Code that does not exist in the Link_Store, THEN THE URL_Shortener SHALL respond with status 404 and a JSON error message.
4. IF a Client sends a GET request to /{short_code} for a Short_Code that does not exist in the Link_Store, THEN THE URL_Shortener SHALL leave all Click_Counts unchanged.

### Requirement 5: Read link details

**User Story:** As a client, I want to read link details through the API, so that I can check click counts programmatically.

#### Acceptance Criteria

1. WHEN a Client sends a GET request to /api/links/{short_code} for an existing Short_Code, THE URL_Shortener SHALL respond with status 200 and a JSON body containing the Short_Code, the Original_URL, the creation timestamp, and the Click_Count.
2. IF a Client sends a GET request to /api/links/{short_code} for a Short_Code that does not exist, THEN THE URL_Shortener SHALL respond with status 404 and a JSON error message.

### Requirement 6: Stats page

**User Story:** As a user, I want a small stats page, so that I can see all links and their click counts in a browser.

#### Acceptance Criteria

1. WHEN a Client sends a GET request to /stats, THE URL_Shortener SHALL respond with status 200 and the Stats_Page as HTML.
2. THE Stats_Page SHALL list every Link with its Short_Code, Original_URL, and Click_Count.
3. WHEN the Link_Store contains no Links, THE Stats_Page SHALL display a message stating that no links exist.
4. THE Stats_Page SHALL escape Original_URL values so that stored text is displayed as text and not interpreted as HTML.

### Requirement 7: Local SQLite-backed runtime

**User Story:** As a developer, I want the service to persist data in SQLite and run locally, so that the demo is easy to start and inspect.

#### Acceptance Criteria

1. THE URL_Shortener SHALL store all Links in a SQLite database file.
2. WHEN the URL_Shortener starts and the SQLite database file does not exist, THE URL_Shortener SHALL create the file and the required tables.
3. WHEN the URL_Shortener restarts, THE URL_Shortener SHALL retain all previously stored Links and Click_Counts.
4. THE URL_Shortener SHALL start with the command `uvicorn` on a local port and listen on 127.0.0.1 by default.
5. THE URL_Shortener SHALL provide a list of Python dependencies in a requirements file.
