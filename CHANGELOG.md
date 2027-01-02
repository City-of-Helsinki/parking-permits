# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.0](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.17.1...parking-permits-v2.0.0) (2027-01-02)


### ⚠ BREAKING CHANGES

* simplify low-emission-/discount-logic

### Features

* Add migration for field change ([97ceaa6](https://github.com/City-of-Helsinki/parking-permits/commit/97ceaa655da81e9fa26e1155196128ca2f87c314))
* Add support for CORS_ALLOWED_ORIGIN_REGEXES in settings ([60fc435](https://github.com/City-of-Helsinki/parking-permits/commit/60fc435b3d764054e0049067dc060d6622db0039))
* Block customer permit changes during subscription renewal ([3ec21a4](https://github.com/City-of-Helsinki/parking-permits/commit/3ec21a4d6cd492af4047fe3180df5e0957f9788a))
* Configure SECURE_PROXY_SSL_HEADER for trusted proxies ([64cfe22](https://github.com/City-of-Helsinki/parking-permits/commit/64cfe222f348fd33780fd1270cee6b4979e95d12))
* Default for missing vehicle power types ([2cc03c5](https://github.com/City-of-Helsinki/parking-permits/commit/2cc03c5eb733d3dc65234f537befb33de012beb0))
* Enable Helsinki Login for Django admin ([a5bfc60](https://github.com/City-of-Helsinki/parking-permits/commit/a5bfc607078e09acdbd09aefa1241a9f91f5d2ac))
* Enforce secondary permit rules against primary permit ([347c3aa](https://github.com/City-of-Helsinki/parking-permits/commit/347c3aa459ed50756c75dd1f654f2ccc36a0e767))
* Expose authenticated user parking groups ([113bd83](https://github.com/City-of-Helsinki/parking-permits/commit/113bd83997411afc49594ef70c94e11d4dcb6a44))
* Increase vehicle max weight limit to 4250kg ([8b711f2](https://github.com/City-of-Helsinki/parking-permits/commit/8b711f27427920b8714bece0c6d7a1b611aeb63c))
* Prepare backend for Sentry Cloud migration ([ebf0d36](https://github.com/City-of-Helsinki/parking-permits/commit/ebf0d36de1d980a76b75e96faeafc2862c5e0524))
* Secure Talpa webhook endpoints ([f98d3a8](https://github.com/City-of-Helsinki/parking-permits/commit/f98d3a8c01d57ba53c9e3b92284035ed8f93d9bd))
* Simplify low-emission-/discount-logic ([62ef4ae](https://github.com/City-of-Helsinki/parking-permits/commit/62ef4ae7ae40665250b53776381706129e5f1826))
* Support locally managed admin roles ([9c4d3b4](https://github.com/City-of-Helsinki/parking-permits/commit/9c4d3b496b56efd07a07a83ef7378f2d53ad6f66))
* Update traficom field to support datetime ([66bc571](https://github.com/City-of-Helsinki/parking-permits/commit/66bc571ac5819ea007515f43007097b736225813))
* Use django-helsinki-health-endpoints for readiness and healthz ([43e771d](https://github.com/City-of-Helsinki/parking-permits/commit/43e771da0c0f6b427f9b0f160c8470c0cdcf47b8))
* Warn on unexpected open-ended permit renewal extensions ([f126ba3](https://github.com/City-of-Helsinki/parking-permits/commit/f126ba33818a51cfe4d0b418d935928cec2ada6d))


### Bug Fixes

* Allow vehicle replacements on unpaid fixed-period permits ([d310d80](https://github.com/City-of-Helsinki/parking-permits/commit/d310d8013573393984f011e103f668fac8c96f2c))
* Block new permit at limit when customer has open-ended one ([31f91f9](https://github.com/City-of-Helsinki/parking-permits/commit/31f91f909763940940bd1c4c5dd2b959e780ec8e))
* Calculate prepaid permit refunds from purchased tariffs ([b1c2802](https://github.com/City-of-Helsinki/parking-permits/commit/b1c28028d5bb78feb67b08b22518965aa6f8be6e))
* Cancel subscription in Talpa before ending permit locally ([06a59f4](https://github.com/City-of-Helsinki/parking-permits/commit/06a59f4f52f0c61b6cf493ae07af1e00320503c3))
* Construct Decimal values from strings instead of floats ([273b222](https://github.com/City-of-Helsinki/parking-permits/commit/273b2226671b2c2a78c01e921b0fa7f19eb0218d))
* Detect legacy refund rows on the billing boundary ([b52be94](https://github.com/City-of-Helsinki/parking-permits/commit/b52be94b06481c56c74c12728e50a8e5656867c9))
* Display vehicle max weight in error message ([2989ccd](https://github.com/City-of-Helsinki/parking-permits/commit/2989ccdd24c112b57f91d85a45c64a57baa382ba))
* Drop tracebacks and Sentry events for validation errors ([bb858c0](https://github.com/City-of-Helsinki/parking-permits/commit/bb858c0ef72b1f100e6490c98b6f4302b68537c7))
* Expose end type on admin customer active permits ([39f803e](https://github.com/City-of-Helsinki/parking-permits/commit/39f803e4a981b3a055b837bff3c79c7766bd297b))
* Fall back to Finnish names in Swedish address properties ([7fe1adb](https://github.com/City-of-Helsinki/parking-permits/commit/7fe1adb9adffd7c94a83d5546ebf17392c523ab1))
* Fallback for missing vehicle power type name ([34217e8](https://github.com/City-of-Helsinki/parking-permits/commit/34217e86bb589979defbc62b6beb4a7f44b7c3cd))
* Fix 'can-extend-permit'-property ([393933a](https://github.com/City-of-Helsinki/parking-permits/commit/393933afc209cd15c1966a5b550277d96f3f41eb))
* Fix typo in translation ([a67d3c2](https://github.com/City-of-Helsinki/parking-permits/commit/a67d3c234ee4c6b508575d731bb9587943404a7f))
* Ignore omitted permit address for security ban address change ([e703431](https://github.com/City-of-Helsinki/parking-permits/commit/e703431fa27884305a72b6ebae2915c5a5468a4b))
* Improve CORS_ALLOWED_ORIGIN_REGEXES parsing in settings ([2d4bcda](https://github.com/City-of-Helsinki/parking-permits/commit/2d4bcda4cee3c8dac66a9676b8ea97aa3e09bf99))
* Improve Gunicorn access and application logging ([9d14510](https://github.com/City-of-Helsinki/parking-permits/commit/9d14510c3ec491a6e4c74ea2cb06a5da64c34f71))
* Isolate failures in automatic permit expiration ([741e224](https://github.com/City-of-Helsinki/parking-permits/commit/741e224bf64f1539eec6737ef73663d7a67a04a1))
* Keep each billing date when ending both open-ended permits ([eed613b](https://github.com/City-of-Helsinki/parking-permits/commit/eed613bea0d0e9a796edf3c859a24be11cb5360c))
* Keep existing vehicle in temporary vehicle fallback ([5e64f08](https://github.com/City-of-Helsinki/parking-permits/commit/5e64f08971f4b101730fe250030a8433b0e487c2))
* Lock permits before calculating ending refunds ([34e964c](https://github.com/City-of-Helsinki/parking-permits/commit/34e964c8586ac216c3618e256f63b9e6a46da144))
* Make order item tariff snapshots read-only in admin ([4505606](https://github.com/City-of-Helsinki/parking-permits/commit/4505606ef90e2ae1ed43f16ae3d10746f218198c))
* Preserve completed payments during timeout cancellation ([b5867a9](https://github.com/City-of-Helsinki/parking-permits/commit/b5867a912191a6004461d6921ea31892bcebf39e))
* Prevent duplicate permits and repeated payment processing ([191786f](https://github.com/City-of-Helsinki/parking-permits/commit/191786f12444dbe0c5d151fe7c864abd703918f5))
* Prevent null vehicle power type names ([0049376](https://github.com/City-of-Helsinki/parking-permits/commit/004937643298beff51e5f1699a8a90f40f4ecdd6))
* Prevent staff from changing superuser passwords ([07116b9](https://github.com/City-of-Helsinki/parking-permits/commit/07116b960919ab62770e762d7f1bd7d74ddc6c97))
* Promote open-ended secondary when admin ends primary ([5c71181](https://github.com/City-of-Helsinki/parking-permits/commit/5c7118139cde33c126c729aee13bb0afe2124617))
* Reconcile legacy permit refunds and checkout pricing ([2dd4a8c](https://github.com/City-of-Helsinki/parking-permits/commit/2dd4a8c984762f34a95ecc597a05c54472a82e08))
* Reject renewal of ended open-ended permits ([3b3ca45](https://github.com/City-of-Helsinki/parking-permits/commit/3b3ca45140223698b53c0e40e72163c6cb8eb55b))
* Remove always-true and always-false conditions ([90e09db](https://github.com/City-of-Helsinki/parking-permits/commit/90e09db5cd755e81ec63ec8df10711766c727f28))
* Require customer email before creating an order ([d32332a](https://github.com/City-of-Helsinki/parking-permits/commit/d32332a2bcb8e94681598f8b435a60ed56cc81fa))
* Require matching contract types for resident permits ([70a862d](https://github.com/City-of-Helsinki/parking-permits/commit/70a862dbae33b721a2bce105c1409c26717e8eb2))
* Restore swagger schema for payment webhook ([8555f68](https://github.com/City-of-Helsinki/parking-permits/commit/8555f68aba150bd4899c1833d686ce7675cec9a3))
* Restrict Django admin group mutations to superusers ([29567f7](https://github.com/City-of-Helsinki/parking-permits/commit/29567f7dde2cd40c71b3fc89f4765e677939019b))
* Serialize Decimal values for GraphQL Float fields ([65f365d](https://github.com/City-of-Helsinki/parking-permits/commit/65f365def55bfa60b3365bedc975aa31ed3de6b7))
* Serialize GEOS geometry input as JSON ([9324481](https://github.com/City-of-Helsinki/parking-permits/commit/9324481fcbbf381f98b998df66a05e7a299b46ef))
* Serialize GraphQL querysets synchronously ([dc8c77b](https://github.com/City-of-Helsinki/parking-permits/commit/dc8c77b49869dc9acec54b3870efc9ddde0e9f45))
* Skip permits already scheduled to end in bulk termination ([d8e73f9](https://github.com/City-of-Helsinki/parking-permits/commit/d8e73f932890cee47422d3ff1bb324cc5020f187))
* Use correct defaults when creating power type ([256ed43](https://github.com/City-of-Helsinki/parking-permits/commit/256ed4377ce1cda78befcf7571c7e4e2c8c1db35))
* Validate customer email addresses ([c20342a](https://github.com/City-of-Helsinki/parking-permits/commit/c20342a7c6122879b68e903bacec8ec3ec14027c))
* Validate open-ended secondary only at purchase start ([e06e7ad](https://github.com/City-of-Helsinki/parking-permits/commit/e06e7add20601a013cd52dcff7eff9aee609e030))


### Dependencies

* Bump django from 5.2.18 to 5.2.20 ([e8b1864](https://github.com/City-of-Helsinki/parking-permits/commit/e8b186466eb86f1d7e7e4de86ba07f8a99f9fc03))
* Bump django-resilient-logger ([cdcdad3](https://github.com/City-of-Helsinki/parking-permits/commit/cdcdad36d530a47ea0ee6539907bc12cfbe1373e))
* Bump graphql-core from 3.3.0 to 3.3.1 ([f6803a3](https://github.com/City-of-Helsinki/parking-permits/commit/f6803a39ebeeabdbce46d1237190f0bf51f789ca))
* Bump setuptools from 84.0.0 to 84.1.0 ([b81c494](https://github.com/City-of-Helsinki/parking-permits/commit/b81c494b03791a0d87f95640a3ffdfff1c2ec734))
* Bump sqlparse from 0.6.0 to 0.6.1 ([b904ff5](https://github.com/City-of-Helsinki/parking-permits/commit/b904ff59a83b63cd5af45ef3fdbfbd14e33b04ed))
* Bump urllib3 from 2.7.0 to 2.8.0 ([2665c6f](https://github.com/City-of-Helsinki/parking-permits/commit/2665c6f2231555e5f6a833ddc1732c2a7081504f))
* Update django-helusers to version 1.3.2 ([ed1c7e5](https://github.com/City-of-Helsinki/parking-permits/commit/ed1c7e52aa23ed6850aa4ad98be511f6b9a30fa3))
* Update django-logger-extra to 1.4.0 ([8c2365b](https://github.com/City-of-Helsinki/parking-permits/commit/8c2365bc91f8fdd6ed11524a4d73746d6062ce18))
* Update oauthlib to version 4.0.1 ([050008f](https://github.com/City-of-Helsinki/parking-permits/commit/050008f51d4b4af11b5045ecf88c874d5d952424))
* Update packages ([2e72d7a](https://github.com/City-of-Helsinki/parking-permits/commit/2e72d7a660629d960c321fe8fdc314d9b2d4e607))
* Update packages within constraints ([265e4eb](https://github.com/City-of-Helsinki/parking-permits/commit/265e4ebef428c8ff8e09c7df99343a1df4ef8188))
* Update pre-commit tool versions ([066bc60](https://github.com/City-of-Helsinki/parking-permits/commit/066bc60628d0c700726d633ff148834083320a62))


### Documentation

* Document local admin role testing ([bb15e75](https://github.com/City-of-Helsinki/parking-permits/commit/bb15e750d19d7a215415e13571a68ab2393d78a8))

## [1.17.1](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.17.0...parking-permits-v1.17.1) (2026-09-03)


### Bug Fixes

* Send empty strings instead of null in Talpa accounting ([ca7c34d](https://github.com/City-of-Helsinki/parking-permits/commit/ca7c34d21eb25720c2c86fbc0ebd8bd6296559e8))

## [1.17.0](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.16.0...parking-permits-v1.17.0) (2026-09-03)


### Features

* --group-by-zone flag for permit count script ([ad23f04](https://github.com/City-of-Helsinki/parking-permits/commit/ad23f04a2ad1a23d9d85fb6e9e7265d7bdc0d06d))


### Bug Fixes

* Avoid logging customer address details ([6d5324a](https://github.com/City-of-Helsinki/parking-permits/commit/6d5324a1689aa6c07e2308e03a63a9844a12bc8f))
* Avoid logging national id number in DVV service ([e1ea60a](https://github.com/City-of-Helsinki/parking-permits/commit/e1ea60a67ff4de04c28d999a2887b9b024a0083f))
* Avoid logging vehicle registration number ([301c123](https://github.com/City-of-Helsinki/parking-permits/commit/301c123aed673f8daf3c68016c618d65971d023e))
* Force test environment for resilient logger config ([22dc67e](https://github.com/City-of-Helsinki/parking-permits/commit/22dc67ee1e9b1173bc6bdd30d98692214add3a20))
* Reuse matching accounting instead of duplicating ([a67ccef](https://github.com/City-of-Helsinki/parking-permits/commit/a67ccef161ed4ebac8d65489284e83d5f7fa735b))

## [1.16.0](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.15.0...parking-permits-v1.16.0) (2026-08-27)


### Features

* Count permits that were valid on given date ([176d5b9](https://github.com/City-of-Helsinki/parking-permits/commit/176d5b949d8659c2912d0b5f8cc8e89bd44758f8))


### Bug Fixes

* Cap secondary permit end date correctly ([398fc67](https://github.com/City-of-Helsinki/parking-permits/commit/398fc67289510eb6f1ea8ddfff91b425cd4be2b4))
* Type coersion error ([e75de17](https://github.com/City-of-Helsinki/parking-permits/commit/e75de17f69c464a4075d377b3c353aaffd324a28))


### Dependencies

* Update dependencies ([a9bb73d](https://github.com/City-of-Helsinki/parking-permits/commit/a9bb73d3c9fe2d1fb7a0b5794eeb7b04a1532bb9))
* Update psycopg ([55830aa](https://github.com/City-of-Helsinki/parking-permits/commit/55830aa5dff93e792c2fb7d8c45e37548beb4e32))

## [1.15.0](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.14.4...parking-permits-v1.15.0) (2026-07-07)


### Features

* Delete temp vehicles during anonymization ([b6fd810](https://github.com/City-of-Helsinki/parking-permits/commit/b6fd810dd642bdb82cf8cb31df03c5a3d46595e4))
* Null address-links upon anonymization ([36a43a3](https://github.com/City-of-Helsinki/parking-permits/commit/36a43a3efca5a41a6a6d1f88e349f2ce994b488c))
* Null company address upon anonymization ([3a51431](https://github.com/City-of-Helsinki/parking-permits/commit/3a51431c8a4308893a621d45d3f9c715a132175f))
* Unlink permit vehicles on anonymization ([59772df](https://github.com/City-of-Helsinki/parking-permits/commit/59772df7cdf76efd3b60b1316dd7bbf4f85318d1))


### Bug Fixes

* Remove temp vehicle users on anonymization ([a842673](https://github.com/City-of-Helsinki/parking-permits/commit/a84267359e11aaa9a5b945ba8c88534455ec525b))


### Dependencies

* Update dependencies ([e344bc0](https://github.com/City-of-Helsinki/parking-permits/commit/e344bc029e80f41aff980a2bbcc818e547bb7ced))

## [1.14.4](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.14.3...parking-permits-v1.14.4) (2026-06-17)


### Bug Fixes

* Add Content-Type header to DVV-queries ([d47abde](https://github.com/City-of-Helsinki/parking-permits/commit/d47abde92f8358b1d50f45b712abd077993cea61))


### Dependencies

* Bump cryptography from 46.0.7 to 48.0.1 ([94c52b5](https://github.com/City-of-Helsinki/parking-permits/commit/94c52b5e9609beef88ffb254d73a61fb31ca79d9))

## [1.14.3](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.14.2...parking-permits-v1.14.3) (2026-06-05)


### Bug Fixes

* Null tmp vehicle user-link when deleting user ([e6ea91f](https://github.com/City-of-Helsinki/parking-permits/commit/e6ea91f1fd7db9e6aead76c337ae158bcac4977f))

## [1.14.2](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.14.1...parking-permits-v1.14.2) (2026-06-03)


### Bug Fixes

* Null protected user-links when deleting user ([160346b](https://github.com/City-of-Helsinki/parking-permits/commit/160346ba1ac39ea18da24ecdf543c5509ef23b56))
* Remove user on anonymization ([71b10a0](https://github.com/City-of-Helsinki/parking-permits/commit/71b10a0cc8e4e11a66358f6d8eb767b7e9e61dcb))
* Vehicleuser anonymization with null SSN ([31b4755](https://github.com/City-of-Helsinki/parking-permits/commit/31b4755261f2a6ca3a3b47db110366ab957e0463))


### Dependencies

* Bump authlib from 1.6.11 to 1.6.12 ([8550c3e](https://github.com/City-of-Helsinki/parking-permits/commit/8550c3ee847aa3834332d12241b3aa2f842d5a4a))
* Bump django from 5.2.13 to 5.2.14 ([cb4a96b](https://github.com/City-of-Helsinki/parking-permits/commit/cb4a96b2be87ebb74a700246b3210e3f503f581d))
* Bump pip from 26.0 to 26.1 ([9d854fc](https://github.com/City-of-Helsinki/parking-permits/commit/9d854fcabf4cfe86c9f9a2cc41121d364d8a7897))
* Bump urllib3 from 2.6.3 to 2.7.0 ([c43ebc7](https://github.com/City-of-Helsinki/parking-permits/commit/c43ebc703b8bcdc9ecf044c4a968d7fc2b2d916b))

## [1.14.1](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.14.0...parking-permits-v1.14.1) (2026-04-22)


### Dependencies

* Bump authlib from 1.6.9 to 1.6.11 ([0028f8f](https://github.com/City-of-Helsinki/parking-permits/commit/0028f8f0dfeb8f7782d3efd7634c856851838bfe))
* Bump cryptography from 46.0.6 to 46.0.7 ([f52005d](https://github.com/City-of-Helsinki/parking-permits/commit/f52005d2701fc1f62ea2fdfc2b3cb0945368d158))
* Bump django from 5.2.12 to 5.2.13 ([1ad44df](https://github.com/City-of-Helsinki/parking-permits/commit/1ad44dfa9b571cfd20b6cbe28fdb7d910a2dc6e1))
* Bump pytest from 9.0.1 to 9.0.3 ([a898beb](https://github.com/City-of-Helsinki/parking-permits/commit/a898beb7b5e3b8b402b08797f5e083a84c80c4a5))

## [1.14.0](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.13.0...parking-permits-v1.14.0) (2026-04-01)


### Features

* Add is_anonymized-field to customer ([2170984](https://github.com/City-of-Helsinki/parking-permits/commit/2170984d0c97306f7a87a6284ff32df2be2ee4e5))
* Anonymize customer instead of deleting ([57e5f66](https://github.com/City-of-Helsinki/parking-permits/commit/57e5f66d6384fe91db176afde337fc786d1746de))
* Pre-filter anonymizable customers in cron ([615a3c2](https://github.com/City-of-Helsinki/parking-permits/commit/615a3c28aa15c5405f330588e048ad620b2feb33))


### Bug Fixes

* Prevent can_be_anonymized()-bypass ([977598d](https://github.com/City-of-Helsinki/parking-permits/commit/977598dba13e5eaba5cf9b9b8ecd3ead40f4bfe3))
* Re-raise over unused return value ([43660cc](https://github.com/City-of-Helsinki/parking-permits/commit/43660ccebd52bc8a184228d01d29f6d3309c031f))


### Dependencies

* Bump authlib from 1.6.6 to 1.6.9 ([3a542c2](https://github.com/City-of-Helsinki/parking-permits/commit/3a542c2983eb90225bcd92977a6f2628b079e032))
* Bump cryptography from 46.0.5 to 46.0.6 ([5725e38](https://github.com/City-of-Helsinki/parking-permits/commit/5725e387ae1e6d7361801a98ea1c1e39b4d57e83))
* Bump django from 5.2.11 to 5.2.12 ([8e7ecc0](https://github.com/City-of-Helsinki/parking-permits/commit/8e7ecc0e7a431fda23e9209389da5c40f4676ac1))
* Bump ecdsa from 0.19.1 to 0.19.2 ([9ede22d](https://github.com/City-of-Helsinki/parking-permits/commit/9ede22d6a37013bf8d2cf493e1552e54c241e680))
* Bump pyasn1 from 0.6.2 to 0.6.3 ([ea368e1](https://github.com/City-of-Helsinki/parking-permits/commit/ea368e13b9b6f9089d3a537a9cbc0677becd28a7))
* Bump pygments from 2.19.2 to 2.20.0 ([9909aef](https://github.com/City-of-Helsinki/parking-permits/commit/9909aef9efcc5f2d040703a9619f6f21cc877709))
* Bump requests from 2.32.5 to 2.33.0 ([ba07dc1](https://github.com/City-of-Helsinki/parking-permits/commit/ba07dc11e272a3bd129aeccf46907d6ee6274199))

## [1.13.0](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.12.0...parking-permits-v1.13.0) (2026-03-02)


### Features

* Add feedback survey-link to email templates ([245a31e](https://github.com/City-of-Helsinki/parking-permits/commit/245a31e746f37297ee2067ae5e64c58a06a2688d))


### Bug Fixes

* Adjust permit mail footer ([f32340d](https://github.com/City-of-Helsinki/parking-permits/commit/f32340dbf4e32c2c843ebca430429cb2dd5c5f9c))
* Update translations ([0da6ddb](https://github.com/City-of-Helsinki/parking-permits/commit/0da6ddb64721abc5f0ea4a6e88941f32247b824c))


### Dependencies

* Bump cryptography from 46.0.3 to 46.0.5 ([9d24db0](https://github.com/City-of-Helsinki/parking-permits/commit/9d24db024e8e3b71ad93b7eedb9af210be444d04))
* Bump django from 5.2.9 to 5.2.11 ([2448333](https://github.com/City-of-Helsinki/parking-permits/commit/244833360c9e7060ce00e9b02739ea4ee9e4f8e8))
* Bump pip from 25.3 to 26.0 ([c237762](https://github.com/City-of-Helsinki/parking-permits/commit/c2377628a242e16890570f4ac554b388c62e0190))
* Bump wheel from 0.45.1 to 0.46.2 ([619240f](https://github.com/City-of-Helsinki/parking-permits/commit/619240fd8bf7e1ff1d8d04bea53856402b68d17d))

## [1.12.0](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.11.2...parking-permits-v1.12.0) (2026-01-21)


### Features

* Enable new audit logging cron tasks ([832371c](https://github.com/City-of-Helsinki/parking-permits/commit/832371ce894823dcf752d3fc3c31bc412890711a))


### Dependencies

* Bump pyasn1 from 0.6.1 to 0.6.2 ([d0980fd](https://github.com/City-of-Helsinki/parking-permits/commit/d0980fdd6162d9debc4ca889eaa9e01c53ee7fc5))

## [1.11.2](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.11.1...parking-permits-v1.11.2) (2026-01-13)


### Bug Fixes

* Prevent log propagation from all loggers ([24b6213](https://github.com/City-of-Helsinki/parking-permits/commit/24b621338b20071fe28b0c8d24e276867db1f4d5))


### Dependencies

* Bump authlib from 1.6.5 to 1.6.6 ([b949b3f](https://github.com/City-of-Helsinki/parking-permits/commit/b949b3f015756b563132558465d41d02f51ed5c2))
* Bump urllib3 from 2.6.0 to 2.6.3 ([8649511](https://github.com/City-of-Helsinki/parking-permits/commit/864951128e4cf0e272c8822bf4017419a4f3dcd9))

## [1.11.1](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.11.0...parking-permits-v1.11.1) (2026-01-13)


### Bug Fixes

* Prevent django messages propagation ([fed3085](https://github.com/City-of-Helsinki/parking-permits/commit/fed30857b3249161e7a2f65fdab7f89a8920c3a3))
* Utilize python-json-logger formatters ([dc2cca1](https://github.com/City-of-Helsinki/parking-permits/commit/dc2cca1201d2b1b5c60e6577dd2dceca3806811f))


### Dependencies

* Add python-json-logger ([e365a3c](https://github.com/City-of-Helsinki/parking-permits/commit/e365a3c654b56a8c5017de78ad7a49fcc34a662c))
* Bump django-logger-extra ([fad4c97](https://github.com/City-of-Helsinki/parking-permits/commit/fad4c97a8af0744e41221ac585163dc60b5195cc))


### Reverts

* Add python-json-logger ([c146523](https://github.com/City-of-Helsinki/parking-permits/commit/c146523c452e3e59dd0b1f38a52043458864a104))
* Utilize python-json-logger formatters ([81da60c](https://github.com/City-of-Helsinki/parking-permits/commit/81da60c901a70e339ab273481f9f2efe483bb484))

## [1.11.0](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.10.0...parking-permits-v1.11.0) (2026-01-12)


### Features

* Add Traficom basic vehicle query support ([acf10bc](https://github.com/City-of-Helsinki/parking-permits/commit/acf10bcb96d03599bac4c82a8628e4812cc34e1f))
* Calculate daily permit count snapshots ([95b8ed7](https://github.com/City-of-Helsinki/parking-permits/commit/95b8ed73acba2bb4a342958f791383f21cb8f085))
* Change gunicorn logging format to json ([b3f2ba9](https://github.com/City-of-Helsinki/parking-permits/commit/b3f2ba99c0c0c50f650024aa54a2a47b44d4ddee))
* Change logging format to json ([cd4bf7f](https://github.com/City-of-Helsinki/parking-permits/commit/cd4bf7f641728ed6ac85bf44e52454f3ad316863))
* Enable request id logging ([d97acaf](https://github.com/City-of-Helsinki/parking-permits/commit/d97acaf4dade47f131fe45cfa31fcf9b6dd792db))
* Introduce PermitCountSnapshot-model ([c90635e](https://github.com/City-of-Helsinki/parking-permits/commit/c90635ed0ecadf02b57c349e8fa0d24e44e53d0a))
* Management command for daily permit counts ([c4104d6](https://github.com/City-of-Helsinki/parking-permits/commit/c4104d65a5987c10c2cc10514bd29a7881265a66))
* PermitCountSnapshotView-endpoint ([a5d2517](https://github.com/City-of-Helsinki/parking-permits/commit/a5d251753b226f3293ecf37fb2492b268316f638))
* Reintroduce Traficom legacy-API ([4ac588f](https://github.com/City-of-Helsinki/parking-permits/commit/4ac588faf99388ecde7e6f5883798900295ccc28))
* Select fetch-vehicle API by setting ([43d4be8](https://github.com/City-of-Helsinki/parking-permits/commit/43d4be8c70407f01de66c1341a393776a7e5cd80))
* Use django-resilient-logger with audit logs ([104c091](https://github.com/City-of-Helsinki/parking-permits/commit/104c0911db0d305a0cb7855de7a71174f360ff97))


### Bug Fixes

* Change DJANGO_SECRET_KEY to SECRET_KEY ([0980de9](https://github.com/City-of-Helsinki/parking-permits/commit/0980de9acc5fa2e604142f6eeac3a57bbde18a21))
* Ensure zero-count permit count snapshots ([0789921](https://github.com/City-of-Helsinki/parking-permits/commit/0789921177febae14fcfa89f7bde49de9be2bced))
* Fix indentation in CI-config ([d8779d7](https://github.com/City-of-Helsinki/parking-permits/commit/d8779d74eaac2503feba3663cd844b8b73d5a190))
* Fix Traficom-mock dependent resolver-tests ([8ec0cb6](https://github.com/City-of-Helsinki/parking-permits/commit/8ec0cb6876843f36e7a66369b8f1c026da8401e4))
* Traficom SSL-fixes ([6f4c4ef](https://github.com/City-of-Helsinki/parking-permits/commit/6f4c4ef8fc4a6f3a229c847b3a86d329c3fa409d))
* Use legacy Traficom-API by default ([559a16c](https://github.com/City-of-Helsinki/parking-permits/commit/559a16c7ca9b78b54f25df29f1049b352a276993))


### Dependencies

* Add django-logger-extra ([0d5ee96](https://github.com/City-of-Helsinki/parking-permits/commit/0d5ee965bcdbe511ac91a89927952c34e140da8a))
* Bump urllib3 from 2.5.0 to 2.6.0 ([1a1adbb](https://github.com/City-of-Helsinki/parking-permits/commit/1a1adbb3751be0ebfc013791a3e8a3df7555d645))
* Update requirements ([6a58773](https://github.com/City-of-Helsinki/parking-permits/commit/6a5877319b801d30a8a94797dd7fed81f44b4abd))


### Documentation

* Update readme ([0f5d110](https://github.com/City-of-Helsinki/parking-permits/commit/0f5d110efa9bf31f682dc62d58fc3eaadc114277))

## [1.10.0](https://github.com/City-of-Helsinki/parking-permits/compare/parking-permits-v1.9.1...parking-permits-v1.10.0) (2025-11-12)


### Features

* Remove drivers licence fetch ([12c4c6e](https://github.com/City-of-Helsinki/parking-permits/commit/12c4c6e02f3cfc8a0f49f3823866bad267c60cc0))
* Skip DVV-sync with environment variable ([e36287d](https://github.com/City-of-Helsinki/parking-permits/commit/e36287dcf989aaec893123274a6840e2061ed312))
* Use DATABASE_PASSWORD if present in env ([788cd0e](https://github.com/City-of-Helsinki/parking-permits/commit/788cd0e6cbe0aa039e048800792505de76267018))

## [Unreleased]

## [1.9.1] - 2025-10-16

### Fixed

- Do not create superfluous zero-amount refunds for open-ended permits ([41833a9](https://github.com/City-of-Helsinki/parking-permits/commit/41833a94f5857fd084feb2862c3b176f01c9ab79))

## [1.9.0] - 2025-09-25

### Fixed

- Combine dev and test requirements-files ([7a9473c](https://github.com/City-of-Helsinki/parking-permits/commit/7a9473c1ebd03257e61357046634ce4806f55963))
- Handle null end date properly when creating parking permit events ([911b7cc](https://github.com/City-of-Helsinki/parking-permits/commit/911b7cc4d4b0519f97fb74a4368334a74caee3ae))
- Sync permit month count with permit start/end-time when ending the permit ([53f13ce](https://github.com/City-of-Helsinki/parking-permits/commit/53f13cec32e5ca85bcc47ac53bd9ce5fb8b55bf5))
- Prevent subscriptions on fixed period permits ([b30eed9](https://github.com/City-of-Helsinki/parking-permits/commit/b30eed942b808c3de2765154edc981f50e70308c))
- Fix permit unused start date calculation ([5a7e4a4](https://github.com/City-of-Helsinki/parking-permits/commit/5a7e4a4f4d9c1c845763dc9c17a959bed55e002e))
- Do not update packages in Dockerfile ([2aba5fc](https://github.com/City-of-Helsinki/parking-permits/commit/2aba5fc44bd713cb59b7d17d9242d4071317791d))
- Enforce draft order-status when cancelling unpaid permits ([4a61e4f](https://github.com/City-of-Helsinki/parking-permits/commit/4a61e4f61a64875f004c7067742f78123af7df98))
- Fix query for permits latest extension order ([52e9bf8](https://github.com/City-of-Helsinki/parking-permits/commit/52e9bf8e36c4300a631346f14b47c61ea2d01cf8))

### Added

- Centrally enforce unique customer-vehicle-pairs on permits ([d387c7c](https://github.com/City-of-Helsinki/parking-permits/commit/d387c7cc4373977fbeea503b5d20c371e97cf94f))
- Add command to cancel unpaid permits ([4ee82d0](https://github.com/City-of-Helsinki/parking-permits/commit/4ee82d0e5befc898ec808d2b1f069fcf04157c5f))
- Add command to remove broken audit logs ([68540db](https://github.com/City-of-Helsinki/parking-permits/commit/68540dbc3698b965ef14047bcb5ee1b930b03ee0))
- Add command to fix broken audit log targets ([6848908](https://github.com/City-of-Helsinki/parking-permits/commit/6848908dca287cdf7d772c42748244fe4d1f0f21))

### Changed

- Use separate dev/prod container build stages ([908a460](https://github.com/City-of-Helsinki/parking-permits/commit/908a460e0e0f57b1c12586a9ecddd095e5e9c753))
- Change Dockerfile base image ([8c213d6](https://github.com/City-of-Helsinki/parking-permits/commit/8c213d69aac5774bcc19275a303b07150572fa23))
- Allow refunding for all permits ([9bc8a24](https://github.com/City-of-Helsinki/parking-permits/commit/9bc8a24b346095e070d4322b0bf4aa36c4c5d33e))
- Remove audit logging from customer-field query ([f42451e](https://github.com/City-of-Helsinki/parking-permits/commit/f42451e332818b4e36016956ee5133ac72d89b05))
- Approve only the latest extension request when processing order payment ([a8d20cd](https://github.com/City-of-Helsinki/parking-permits/commit/a8d20cdc3fe038b5fcab184cefd2fde214b144c5))

## [1.8.1] - 2025-05-27

### Fixed

- Auto-deactivate expired temporary vehicles ([43c008e](https://github.com/City-of-Helsinki/parking-permits/commit/43c008ebdb8aad28387f48dc4d5b9a441e6d27aa))
- Use all requirements-files in Dockerfile ([fff588a](https://github.com/City-of-Helsinki/parking-permits/commit/fff588ad04002432dc481adf346ecd2f7a565503))
- Show full permit detail history ([ca7d93e](https://github.com/City-of-Helsinki/parking-permits/commit/ca7d93e6c476504eadde81f1c78fe6b926e56759))

## [1.8.0] - 2025-05-15

### Added

- Remind permit expiration in 1 week or 1 day ([68f240e](https://github.com/City-of-Helsinki/parking-permits/commit/68f240e0b65514d83af7a4e2c0423eb604ec01b1))
- Add permit end time to expiration remind ([0539567](https://github.com/City-of-Helsinki/parking-permits/commit/0539567202fcc2e1937a39cb1706da5305b7ab1b))
- Remove dates from active temporary vehicle ([a3275ec](https://github.com/City-of-Helsinki/parking-permits/commit/a3275ec159fefd06b0e5ea1f1fc5d30426cc0ff5))
- Limit webshop temporary vehicle creation ([e1a9e89](https://github.com/City-of-Helsinki/parking-permits/commit/e1a9e893d85b3d0038656ada71e06f8d2cd49034))
- Improve expiration remind email messages ([6586d19](https://github.com/City-of-Helsinki/parking-permits/commit/6586d193b146b770d4cdbb8c4efd21c6e0aca422))
- Refund emails via admin request for approval ([9c5bd3c](https://github.com/City-of-Helsinki/parking-permits/commit/9c5bd3c76a57fa2251e1e9ff1c53dba978d716be))

### Fixed

- Call correct temporary vehicle event function ([78bee6c](https://github.com/City-of-Helsinki/parking-permits/commit/78bee6c2e0599da7b81cd2b49000034f7bbddfe3))

## [1.7.2] - 2025-05-08

### Fixed

- Increase decimal rounding accuracy ([dc4b8a4](https://github.com/City-of-Helsinki/parking-permits/commit/dc4b8a4e0b0c5bad86ee35af55b53854544b2e91))

## [1.7.1] - 2025-05-01

### Fixed

- Add links to email footer ([493611d](https://github.com/City-of-Helsinki/parking-permits/commit/493611d8f3ab0850092fa80bad3ebcb9271b626f))
- Use prefetch_related in refund approval ([d79e244](https://github.com/City-of-Helsinki/parking-permits/commit/d79e2444457db1116b1c0ec799be73a5faa0d273))

## Dependencies

- Update requirements ([27b16bf](https://github.com/City-of-Helsinki/parking-permits/commit/27b16bf881bd887bc1443dd103a3d911378df694))

## [1.7.0] - 2025-04-28

### Added

- Delete outdated preliminary permits via cronjob ([cce6be3](https://github.com/City-of-Helsinki/parking-permits/commit/cce6be33db15d99ea449a90b5ea43da41adf32f3))

### Fixed

- Improve special character handling ([60aa672](https://github.com/City-of-Helsinki/parking-permits/commit/60aa6726ba12e00e103c9b373ab268110d6376dd))
- Update open-ended end time calculation ([6eae382](https://github.com/City-of-Helsinki/parking-permits/commit/6eae38257e64476762f0379a790006eed27410b3))
- Refund only confirmed extension requests ([6e704f1](https://github.com/City-of-Helsinki/parking-permits/commit/6e704f1cb400b1f3c047c29df9a180fa9b8c82fd))

### Dependencies

- Update requirements ([27b16bf](https://github.com/City-of-Helsinki/parking-permits/commit/27b16bf881bd887bc1443dd103a3d911378df694))

## [1.6.2] - 2025-03-06

### Fixed

- Fix permit getting wrong price ([859dd36](https://github.com/City-of-Helsinki/parking-permits/commit/859dd36b171d41eca38cc46d091f283a46ae2551))
- Add hard limit for amount of returned products ([518cf4d](https://github.com/City-of-Helsinki/parking-permits/commit/518cf4db675329f9b148c79bef0c0e56bc134f5f))
- Don't disable temporary vehicle immediately when ending permit ([01f84ad](https://github.com/City-of-Helsinki/parking-permits/commit/01f84ada0e7bab600f880e21d33c8fe57f7e0a4c))

## [1.6.1] - 2024-12-20

### Fixed

- Enhance open-ended permit end time calculation ([75f7006](https://github.com/City-of-Helsinki/parking-permits/commit/75f7006073a3bbe0b052743b9b7ab8441ccdcfc2))

## [1.6.0] - 2024-12-19

### Added

- Add emails_handled-flag to AnnouncementAdmin ([39e0b0c](https://github.com/City-of-Helsinki/parking-permits/commit/39e0b0cdfe55fae55ec2aef7707ba01ad0f3bf83))
- Add more logging to Talpa PaymentView ([7e7b612](https://github.com/City-of-Helsinki/parking-permits/commit/7e7b6123cc7ff4d149b5c03bf55c8ad57fd218b0))
- Improve permit automatic expiration tests ([e4f3334](https://github.com/City-of-Helsinki/parking-permits/commit/e4f3334e43a93b349ef0429ab50e25f5864da886))

### Changed

- Handle announcement emails from management command ([337b3a4](https://github.com/City-of-Helsinki/parking-permits/commit/337b3a4ddc15516c751dd72a512f70322d73d6ab))

### Fixed

- Fix issue with low emission consent command ([6a1e816](https://github.com/City-of-Helsinki/parking-permits/commit/6a1e81645c83d62c1786e1c8da000e3b786b17bf))
- Mark open-ended order items as refunded first time ([97e17bb](https://github.com/City-of-Helsinki/parking-permits/commit/97e17bbeaab16cf200d385f3e3f4a3160486a63c))
- Update to use next vehicle in new order ([b3ed47a](https://github.com/City-of-Helsinki/parking-permits/commit/b3ed47ae6526c2004acf175c42d1dd88c6c792fb))

## [1.5.0] - 2024-12-09

### Added

- Add support for webshop permit preliminary status ([d8b3846](https://github.com/City-of-Helsinki/parking-permits/commit/d8b38460c1ef77d83cd05117308f1ed5ff1d4dc2))
- Enable login for both Tunnistamo and KeyCloak ([3365134](https://github.com/City-of-Helsinki/parking-permits/commit/3365134237d0c4672a1b147d353a7bc4b00876db))
- Add management command to change consent_low_emission_accepted to False ([03e440e](https://github.com/City-of-Helsinki/parking-permits/commit/03e440e703d422d53bae973d99b27f3fd0b5a1b5))
- Allow StatusLog searches ([a7d35c2](https://github.com/City-of-Helsinki/parking-permits/commit/a7d35c2e9022c8abf6ac8cf66af35519dad0116c))
- Add id to OrderItemAdmin list display ([021c8da](https://github.com/City-of-Helsinki/parking-permits/commit/021c8da55acad6c4256c7090d3e07d0d1934db6e))

### Changed

- Update OIDC auth accepted audience format to list ([3b81294](https://github.com/City-of-Helsinki/parking-permits/commit/3b81294ef2750a84e66b210be3972c04c4bc9807))
- Update customer permit tests ([31128aa](https://github.com/City-of-Helsinki/parking-permits/commit/31128aa0ad39c4bd2752793f682bdf5c5591590d))
- Update Django Admin search fields ([37bd5d9](https://github.com/City-of-Helsinki/parking-permits/commit/37bd5d960acae3b5331f61fc327f76294e8791b2))
- Update existing draft permit if it exists ([c0ca12a](https://github.com/City-of-Helsinki/parking-permits/commit/c0ca12acfd6c56f1255754d61054099e6649b3b1))
- Update permit renewal end time calculation ([a0d4528](https://github.com/City-of-Helsinki/parking-permits/commit/a0d4528da7a815e5350f3d08d2357508345c18a8))
- Update Django Admin fields and ordering ([40257ca](https://github.com/City-of-Helsinki/parking-permits/commit/40257ca87dee3cbb243788829f3d31acbf5aa662))

### Fixed

- Fix a date bug where there might be gaps in days sent to Talpa ([3d1122c](https://github.com/City-of-Helsinki/parking-permits/commit/3d1122c42fcc3bbe9a6f7ef9c1069670dbc94e34))
- Increase Gunicorn header size limit ([e2d9803](https://github.com/City-of-Helsinki/parking-permits/commit/e2d98030108d8d410dcd8ce9a4523ba319623a37))
- Limit order items refunding to one time only ([81e4368](https://github.com/City-of-Helsinki/parking-permits/commit/81e43688f54274828d02d8e6ad5bc85036999e83))
- Update open-ended permit months left calculation ([24a8e9e](https://github.com/City-of-Helsinki/parking-permits/commit/24a8e9ed6f7911a7faa439064cb7d82e838b1ffb))

## [1.4.0] - 2024-11-25

### Added

- Allow draft permit creation in admin resolvers ([be80a24](https://github.com/City-of-Helsinki/parking-permits/commit/be80a2403783b471658240323aa15756f75f758f))

### Changed

- Keycloak backend integration ([d8ed26d](https://github.com/City-of-Helsinki/parking-permits/commit/d8ed26d01e5fe0d403270226e87be59d96e2b60b))
- Enable helusers migration ([8e3bc92](https://github.com/City-of-Helsinki/parking-permits/commit/8e3bc92cf2089f0c5b0fcf8f1fff6f2db38abb70))

### Fixed

- Update helsinki profile to use POST requests ([0b10293](https://github.com/City-of-Helsinki/parking-permits/commit/0b10293f3239f255f2beaa256eeab950f0801dac))
- Send email to customer when extension is created ([24b6adf](https://github.com/City-of-Helsinki/parking-permits/commit/24b6adfe03a9e4f7518f9f3e5ed4b1b013c6b098))

## [1.3.0] - 2024-11-14

### Added

- Accounting support for products ([7801d6d](https://github.com/City-of-Helsinki/parking-permits/commit/7801d6dad2a539b766b98b4e18855137308eb3b8))
- Update OrderAdmin to display all distinct VATs ([eafcc58](https://github.com/City-of-Helsinki/parking-permits/commit/eafcc588f764ef4356accb9d4a56a17792e6cdd6))
- Add DVV-checks for Talpa rights of purchase (disabled for now) ([11a1f74](https://github.com/City-of-Helsinki/parking-permits/commit/11a1f74c49dd09907f68e72a3d8600a25ed4ec2a))

### Changed

- Refactor Refund creation to own utility ([0c2d613](https://github.com/City-of-Helsinki/parking-permits/commit/0c2d61311f307ccce34eab8138a375c2dc9b8fe1))
- Calculate vehicle change refunds as VAT-based ([4c221c7](https://github.com/City-of-Helsinki/parking-permits/commit/4c221c77e42239b128325c00732f4a5064f801c9))
- Update refund order linking and vats ([8d0275f](https://github.com/City-of-Helsinki/parking-permits/commit/8d0275fb3ef1fdd62ecb7d4686d3e24b6653ee9e))
- Update address change functionality ([776f0cc](https://github.com/City-of-Helsinki/parking-permits/commit/776f0ccfe5242e31557cc108d4ec71f13c41de07))
- Update VAT-based refund calculation ([2c90a05](https://github.com/City-of-Helsinki/parking-permits/commit/2c90a05d4127f25354c14e63c211861cc21422d6))
- Update refund to support multiple orders ([d33af03](https://github.com/City-of-Helsinki/parking-permits/commit/d33af03538d1cd78a070e8d987e1e0ea3482f26f))
- Update unused items calculation ([be7e7c2](https://github.com/City-of-Helsinki/parking-permits/commit/be7e7c2582ea3708e47a788b0e69c80e4e700c63))

### Fixed

- Fix end times for open ended permits ([5dc3423](https://github.com/City-of-Helsinki/parking-permits/commit/5dc34237dd6fe228598ae0d11345d7170878d2d6))
- Fix Talpa order renewal vat format ([947b243](https://github.com/City-of-Helsinki/parking-permits/commit/947b2434885d7dc74c7276efa0c18718100f65c6))


## [1.2.4] - 2024-11-04

### Added

- Add apt-get update to CI workflow ([5be5e73](https://github.com/City-of-Helsinki/parking-permits/commit/5be5e73c1caa1d92273006098d01009ab240935b))

### Changed

- Revert "Fix open ended permit end time calculation" ([56b293f](https://github.com/City-of-Helsinki/parking-permits/commit/56b293ffc931b04054c1635a895249529e2eedc8))
- Use raw id fields in OrderItemAdmin ([5581984](https://github.com/City-of-Helsinki/parking-permits/commit/5581984b22cf5984d55479978e6fe7b7556e924d))

## [1.2.3] - 2024-10-29

### Added

- Add email max batch and throttle setup ([33ee6f3](https://github.com/City-of-Helsinki/parking-permits/commit/33ee6f365ad116a44fe560285f848538c54a1939))

## [1.2.2] - 2024-10-02

### Changed

- Increase customer name fields max length ([f00d4a1](https://github.com/City-of-Helsinki/parking-permits/pull/544/commits/f00d4a1c301fe1bfe349a172ede3d7f0af36a1df))
- Switch email backend to django-mailer ([b6d916d](https://github.com/City-of-Helsinki/parking-permits/pull/544/commits/b6d916d1392ca01fe2bbe3bb34cbd9090744d4c4))
- Add missing django-mailer settings ([e1c0bb4](https://github.com/City-of-Helsinki/parking-permits/pull/544/commits/e1c0bb44e5214e100dc66b03c5a662882483c69f))
- Add command for sending mail ([9affed7](https://github.com/City-of-Helsinki/parking-permits/pull/544/commits/9affed75aa19733882d5a2bd82cf91b32d5b9d86))

### Fixed

- Use period start and end times in renewal orders ([88a271f](https://github.com/City-of-Helsinki/parking-permits/pull/544/commits/88a271fa4fb5713fa3b4e4793a316db751a83bbe))
- Fix open ended permit end time calculation ([5dbd481](https://github.com/City-of-Helsinki/parking-permits/pull/544/commits/5dbd481f1509d69ee34c5e98d36ac3da2e3ff2c0))

## [1.2.1] - 2024-09-03

### Added

- Add VAT-percents to Django Admin ([305c396](https://github.com/City-of-Helsinki/parking-permits/commit/305c396091d68e49657f1299210e233678edf96b))
- Add vat and vat_percent properties to Order ([0e6612d](https://github.com/City-of-Helsinki/parking-permits/commit/0e6612d6031d9d7ade6a7422b1e6b3ecd2a9a513))

### Fixed

- Wrap accepted refund to list in email sending ([eeebdbc](https://github.com/City-of-Helsinki/parking-permits/commit/eeebdbc4355066ca15eaaaf591861eba1e2f1c02))

## [1.2.0] - 2024-08-30

### Added

- Add VAT and VAT-amount to Refund-model ([d4e72f8](https://github.com/City-of-Helsinki/parking-permits/commit/d4e72f80d6ac20fc85b69c47e843d55f8bbbb31b))
- Add VAT to Refund in Django Admin ([273018b](https://github.com/City-of-Helsinki/parking-permits/commit/273018bd9c34c5456b1d52c0fd83ce91e9fbd1ed))

### Changed

- Update low-emission criteria evaluation rules ([08aeef5](https://github.com/City-of-Helsinki/parking-permits/commit/08aeef571eab6228830ced83c9c4d2028023b5d9))
- Explicitly use Ubuntu 20.04 base image with GitHub Actions ([8c29d7a](https://github.com/City-of-Helsinki/parking-permits/commit/8c29d7a3aa4038350bec140d4f6baa83d9f506e3))
- Update VAT-percentages from Talpa-endpoints ([f79f9dd](https://github.com/City-of-Helsinki/parking-permits/commit/f79f9dda6b258823ec689da2ac8a48b533a87766))
- Update VAT-percentages for Refund ([4afdb80](https://github.com/City-of-Helsinki/parking-permits/commit/4afdb80edf6f1f1fc339a24fa39f43c3fc43a4c2))
- Use AWS ECR Docker image repository ([c7ef79d](https://github.com/City-of-Helsinki/parking-permits/commit/c7ef79d7dd9ca830297a7fd0da2ff301b576db79))
- Change Refund VAT to be dynamic ([8e7ca2f](https://github.com/City-of-Helsinki/parking-permits/commit/8e7ca2fa716569815813bcb31b5e951aa1672f48))
- Change Refund creation to be VAT-based ([1ce4469](https://github.com/City-of-Helsinki/parking-permits/commit/1ce44694eff95ff4a42c3d8012d1242da30c067c))

### Fixed

- Fix price calculation for first days of the month ([f96ebd6](https://github.com/City-of-Helsinki/parking-permits/commit/f96ebd69a737acad40e52df9332d4c257b38f2b0))
- Fix find_next_date-utility function ([326da62](https://github.com/City-of-Helsinki/parking-permits/commit/326da625d2fb8d46ebb1cc918854b35af24d890e))

## [1.1.0] - 2024-06-19

### Added

- Add changelog to project ([2d4300a](https://github.com/City-of-Helsinki/parking-permits/commit/2d4300a6bc329533474e33b861d2e73cc887460c))

### Changed

- Update Python version to 3.11 from CI ([dd07848](https://github.com/City-of-Helsinki/parking-permits/commit/dd0784825344cdf09081b6a7dad937241e1c65d5))
- Update application packages ([f0e2e5c](https://github.com/City-of-Helsinki/parking-permits/commit/f0e2e5c3dd72cfc8102d2e888651b5e60b3d6019))
- Update fi/sv/en translations ([f60e86d](https://github.com/City-of-Helsinki/parking-permits/commit/f60e86d659daf8bf342e294c6c53ddd41becfee5))
- Update Azure CI-settings ([456ddf4](https://github.com/City-of-Helsinki/parking-permits/commit/456ddf40b77952101877d9b7375c596fae4c447d))

### Removed

- Remove obsolete Docker Compose version ([8e3b8ab](https://github.com/City-of-Helsinki/parking-permits/commit/8e3b8ab3d8173b575dc8d55313469b438238cbb0))

## [1.0.0] - 2024-06-12

* PV-76 Initializing a barebone django project by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/1
* PV-39 Dockerization by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/2
* PV-81 Production foundation by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/4
* PV-80 Db dockerization by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/5
* PV-82 Testing foundation by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/6
* PV-85 pre-commit by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/9
* PV-86 Documentation and leftover fixes by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/10
* New pysakoinnin-verkkokauppa project pipeline yamls. by @AnttiKoistinen431a in https://github.com/City-of-Helsinki/parking-permits/pull/11
* PV-88 Feature/ariadne integration by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/12
* PV-106 Foundation/graphql federation by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/13
* Add Python VirtualEnv support by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/14
* PV-108 non-root-user in Docker by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/15
* Adapt project to use RedHat base image with GDAL 3 by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/16
* Parking Permits Datamodel by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/17
* PV-133 PV-131 PV-161 Feature/add DRF by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/18
* Update main by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/19
* Merge pull request #19 from City-of-Helsinki/develop by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/20
* PV-168 Use container_name in compose file by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/21
* Read .env file content to settings on local development by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/23
* Feature/product mapping by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/24
* Product and Price model with GET product endpoint by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/25
* PV-132 Feature/pricing engine low emission by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/26
* PV-172 Feature/pricing engine secondary vehicle by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/27
* Product mapping by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/28
* Product REST API for retrieving products (GET-endpoint) by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/29
* PV-170 Part 1 by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/22
* Add missing module requests to requirements by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/31
* PV-170 Part 2 by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/30
* PV-170 Part 3 by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/32
* PV-132 PR-1 by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/33
* PV-132 PR-2 by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/34
* PV-130 PR-1 by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/35
* PV-130 PR-1 by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/36
* PV-130 PR-2 by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/37
* PV-130 PR-3 by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/38
* PV-177 PR-1 by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/40
* Model update by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/41
* Remove product model by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/42
* Parking zone importer by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/44
* Update views for talpa endpoints by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/45
* Model updates by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/46
* Order/Payment notify rest end point by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/47
* PV-177 extending AddressNode with KMO info by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/43
* PV-203 PV-204 graphql mutation foundation by @sam-hosseini in https://github.com/City-of-Helsinki/parking-permits/pull/48
* Feature/frontend helsinki kmo integration by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/50
* Feature/Address to have city also in swedish by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/51
* Replace all print with logger by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/52
* Get shared product id through graphql by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/53
* Feature/Graphql permits by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/54
* Include Swedish descriptions for parking zones by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/55
* Part 1: Mutations by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/56
* Part 2: Mutations bug fixes by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/58
* Include isLowEmission field in Vehicle node by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/57
* Refactoring and resolving talpa prices by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/59
* Add authentication for endpoints also clean the dead codes by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/60
* Apply schema case fallback resolver by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/61
* Minor bug fixes by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/62
* Creating parking permits by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/63
* Add admin graphql endpoint for parking permits by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/64
* Protect admin graphql with jwt token verifications by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/65
* Update graphql permits query to include more infromation by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/67
* Add missing fields to the priceNode and add endpoint to update registration number by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/66
* Apply ordering to permits query results by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/68
* Add Admin UI env variables to env.example by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/69
* Refactor parking_permits_app admin by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/72
* Add GHA-configuration for running tests by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/70
* Fix the resident ui app graphql endpoint API token verfication by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/71
* Remove pyjwt and JWT_SECRET settings by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/73
* Integrate with SonarCloud by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/74
* Implement permit query filtering for permits query resolver  by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/75
* Add Talpa orderId and subscriptionId to permit by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/76
* Fix minor bug with status value by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/77
* Refactor zone price, improve error handling and add some tests by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/78
* Add graphql resolver for permit detail by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/79
* Track change history for parking permits by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/80
* Editing parking permit by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/82
* Migration for processing status and using timezone as default date time by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/83
* Feature/test delete permit by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/84
* Test case for updating parking permit by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/85
* Add reversion for permits by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/86
* Add admin ui resolver for creating resident permit by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/87
* Use date format only if date exist by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/88
* Improve changelog messages by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/89
* Refund model by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/90
* Update parking permit status and fix saving resident permit by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/91
* Add more fields to vehicle for create resident permit resolver by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/92
* Talpa api-key authorization by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/94
* Talpa status change through notification endpoint on the backend by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/95
* Implemented end permit by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/93
* Disable beta subscription manager by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/96
* Created a common base exception class for all parking permits exceptions by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/97
* Fix management command for creating parking zone by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/98
* Refactor models to accommodate new requirements by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/99
* Mutation for ending valid parking permits by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/100
* Update end time calculation by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/102
* Prevent saving names and address information is security ban is checked by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/101
* Increase refund price for secondary vehicle by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/103
* Subscription id can be null by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/104
* Fix minor graphql schema error by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/105
* Convert string datetime value to datetime object when updating permit by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/106
* Move talpa order to backend by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/108
* Create order and product related models by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/107
* Ending of valid permit should delete all draft permit by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/109
* Add backend resolvers for update (edit) resident permit by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/110
* Refactor management commands and make parking zone name unique by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/111
* Update Dockerfile by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/112
* Update Dockerfile by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/113
* Remove id field from ZoneNode by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/114
* Create orders for customer by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/115
* Add properties to get products from zone instances by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/116
* Multiple price support by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/117
* Update graphql schema for products by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/118
* Rhel beta images doesn't exist so disabling it by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/119
* Store talpa checkout url and receipt url to order instances by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/120
* Feature/django db logger by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/121
* Products resolver by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/122
* Fix tests in test_customer_permit by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/123
* Add graphql resolvers for products queries and mutations by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/124
* Allow setting product vat as percentage value by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/125
* Add create product resolver by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/126
* Skip changelogs for draft permits by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/127
* Fix products date range query by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/128
* Feature/age calculation by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/129
* Fix subscription issue as it can be null by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/130
* Feature/Api docs by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/131
* Update graphql schema and resolvers for saving addresses by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/132
* Add zoneByLocation graphql query by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/133
* Feature/Talpa checkout multiple price by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/134
* Refactor the refund calculate and order renewal for varying product prices by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/135
* Automatic expiration of parking permit by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/136
* Implement GDPR API by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/137
* Add a cron job script that automatically remove obsolte customer data by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/139
* Feature/parkkihubi integration by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/138
* Feature/parkkihubi integration by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/140
* Add refund detail resolver by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/141
* Fix talpa price calculations by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/142
* Fix resident UI end time calculation by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/143
* Return created permit info for createResidentPermit mutation by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/144
* Include page range and count in page info by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/145
* Talpa open ended subscription by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/147
* Add a GraphQL query to get price changes for permit changes by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/146
* Calculate price for talpa and resolve right of purchase by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/148
* Update main branch from develop by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/149
* Fix the refund calculation logic when updating permit by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/150
* Update api docs by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/151
* Using entitlement keys instead of personal Red Hat subscriptions by @SuviVappula in https://github.com/City-of-Helsinki/parking-permits/pull/153
* Get meta from orderItem by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/152
* Send startdate as UTC format to talpa by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/154
* Fix field name for checkout visibility by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/155
* Add description field to ParkingPermit model by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/156
* Prevent saving address if non-disclosure is checked by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/157
* Merge develop to main by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/158
* Move saving profile address into its own function by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/159
* Add resolvers for changing address and related price changes  by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/161
* Merge develop to main by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/162
* Fix open ended price change info format by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/163
* Add missing end_date for open ended price change info by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/164
* Change address extra payment case by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/165
* Traficom integration by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/160
* Fix management command for bootstraping parking permit by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/166
* Add more logging for temporary debug purposes by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/168
* Bump django from 3.2 to 3.2.12 by @dependabot in https://github.com/City-of-Helsinki/parking-permits/pull/167
* Merge develop to main by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/169
* Remove owner/holder filter for admin vehicle resolver by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/170
* Remove non-exist fields when saving vehicles by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/171
* Add DVV integration by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/172
* Include otherAddress in GraphQL CustomerNode and CustomerInput by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/174
* Merge develop to main by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/173
* Add logging for talpa payload and responses by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/175
* Refactor address model by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/176
* Upgrade pip-tools to 6.5.1 and resolve incompatible requirements by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/177
* Upgrade black to 22.3.0 by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/178
* Include additional fields in dvv customer and address data  by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/179
* Add DVV integration environment variables to .env.example file by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/180
* Traficom integration by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/181
* Remove hard coded ssn from resolver by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/182
* Minor refactoring on creating renewal order by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/183
* Make parking permit manager utility methods available for both manager and  queryset by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/185
* Feat/traficom check by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/184
* Query Traficom vehicle details for admin ui vehicle resolver by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/186
* Admin UI Orders list view by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/187
* Update graphql vehicle interface to use low emission fields by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/188
* Merge develop to main by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/189
* Use order item dates for Talpa product description by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/191
* Prevent creating more than 2 permits for the same customer by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/190
* Add LocaleMiddleware and LOCALE_PATHS settings by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/192
* Bump django from 3.2.12 to 3.2.13 by @dependabot in https://github.com/City-of-Helsinki/parking-permits/pull/193
* Update azure-pipelines-develop.yml by @lorand-ibm in https://github.com/City-of-Helsinki/parking-permits/pull/194
* Add batch trigger to azure-pipelines-release.yml by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/197
* Implement csv exporter by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/196
* Vehicle change by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/198
* Add an addresses resolver by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/200
* Vehicle change with refund and talpa order by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/202
* Add address maintenance resolvers by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/201
* Refactor subscription and order models by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/199
* Fix order id changes by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/203
* Fix refund graphql node by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/204
* Restart the parking permit id sequence by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/205
* Add graphql resolvers for low emission criteria CRUD operations by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/206
* Fix vehicle change price changes by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/207
* Refactor permit price calculation for Admin UI by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/208
* Add a total refund amount property by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/210
* Refactor the search filters by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/209
* Add email configurations by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/211
* Send parking permit type to parkkihubi by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/213
* Add language field to customer model and a graphql resolve to save customer language by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/212
* Send emails when parking permit is created/updated/ended by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/214
* Low emission fields fix and get updated permits before sending email by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/216
* PDF-report creation by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/215
* End parking permit by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/217
* Add zone changed property to Permit model by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/218
* Email templates styling fixes by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/219
* Various email templates fixes by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/220
* Validate secondary permit validity period by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/221
* Fix low emissin calculation when emission is 0 by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/222
* Fix parking permit not being able to send email by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/223
* Activate customer language when rendering email message by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/224
* Adjust Permit PDF according to latest layout by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/225
* Fix static files to work with collectstatic by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/226
* Update webshop permit create/update resolvers by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/227
* Allow searching refunds with different search criteria by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/229
* Update requirements-test.txt by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/228
* Update requirements by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/230
* Refund PDF-report by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/231
* Add None-check for paid time by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/232
* Add admin resolvers for accepting refunds and requesting for approval by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/233
* Add refund accepted_at and accepted_by by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/234
* Cron to sync permit with parkkihubi every 30 min by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/235
* Fix conflicted migrations by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/236
* Send emails to customers when refund is created or accepted by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/237
* Fix parkkihubi error while updating response from talpa by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/238
* Refactor object list search, filter and order through object specific forms by @mingfeng in https://github.com/City-of-Helsinki/parking-permits/pull/239
* Encrypted fields for sensitive data by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/240
* Update primary/secondary permit fi-translations by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/241
* Add receipt URL to the response by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/242
* Feat/pv 420 address maintenance by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/244
* Temporary vehicle support by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/245
* Email templating for temporary vehicles by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/246
* Add management commands for the cron jobs by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/248
* Feat/use traficom check variable to validate owners by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/249
* Add pull request template by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/250
* Force Subscription registering process by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/251
* Test for dockerfile without redhat image by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/252
* Add missing .gitconfig-file by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/253
* Remove unneeded .gitconfig-declarations by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/254
* Update SECRET_KEY to be DJANGO_SECRET_KEY by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/255
* Fix dockerfile by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/256
* Fix/talpa endpoints by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/257
* Add Sentry-integration by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/258
* Update address extractor and exclude saving it to database if not in Helsinki by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/259
* Fix bugs related to address after testing sessions by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/261
* Use env template for environment variables by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/262
* Bump django from 3.2.13 to 3.2.15 by @dependabot in https://github.com/City-of-Helsinki/parking-permits/pull/247
* Fix KMO parse_street_name_and_number by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/263
* PV-402: Add support for searching orders by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/260
* Update finnish translations by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/264
* Add price and vat information to the refund template by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/265
* PV-402: Return only distinct orders by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/266
* Retrieve both user addresses from DVV by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/267
* [Snyk] Security upgrade django from 3.2.15 to 3.2.16 by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/269
* Add test address for user Hessu Hesalainen by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/270
* Add is is_order_confirmed calculated property to parking permit by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/271
* Refactor User address handling by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/272
* Translate email-templates by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/273
* Add management command for creating group mapping by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/274
* Parking permit expiration remind email by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/275
* [Snyk] Security upgrade django from 3.2.15 to 3.2.16 by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/268
* Send permit end email on automatic permit ending by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/276
* Feat/PV-280 Role based access control decorators for users by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/277
* Vehicle low emission discount for 3rd party parking providers by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/278
* PV-346: Add database model & endpoints for announcements by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/279
* PV-368: Send announcement emails by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/280
* PV-421/PV-444: Add customer list, retrieve customer by ID, retrieve more customer data, fix GDPR API view by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/281
* Show only vehicle registration number third party emails by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/282
* PV-458: Return empty queryset by default in customer/refund/permit/order forms by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/283
* Allow Traficom check overriding through settings by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/285
* Role base access control by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/284
* PV-459: Add address search parameters by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/286
* Use original permit start time for validity start by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/288
* PV-463: Fix CSV export parameters by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/287
* Fix GDPR permission issue for super admin by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/290
* Fix traficom error for not parsing ssn by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/289
* Add low emission consent to a vehcile change by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/291
* Update Talpa-checkout layout by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/293
* Fix second vehicle adding by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/294
* PV-449: Create audit logger app for structured logging by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/295
* Fix: Add audit_logger to .dockerignore by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/297
* Feat/vehicle power type by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/296
* Add missing vehicle power type from vehicle node by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/298
* Update 2022 low-emission criteria default values by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/299
* Fix: Change VehiclePowerTypeNode's identifier type to String! by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/300
* Reset the month count for permits if primary vehicle is changed by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/301
* Minimum role to create a permit is customer service by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/303
* Fix ending of permit by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/304
* Update project translations by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/305
* Create a refund only if there is a valid refund amount by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/306
* Fix: Fix vehicle power type in vehicle update/create by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/307
* Update JSON serialization to work with proxies by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/308
* Explicitly update also permit address by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/309
* Adjust CSV- and PDF-export lowest role to be preparator by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/313
* PV-449: Add audit logging in resolvers by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/310
* Refund should be created for an open ended permit if not started by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/314
* Fix Admin UI create permit issues by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/315
* End time can not be less than start time by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/316
* Send permit email if payment is done in case order is created by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/317
* Use current timestamp in low-emission discount emails by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/318
* Fix address change refund by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/319
* Validate temporary vehicle start time by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/320
* Fix webshop permit vehicle- and address-change processes by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/321
* Calculate permit total price change with month count by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/322
* Fix permit creation issues by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/323
* Admin UI: Validate permit creation main cases by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/324
* Add temporary vehicle support for admin view by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/325
* PV-350: Add parking permit events by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/327
* Admin UI update permit with change vehicle and change address features by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/326
* Use Python v.3.9 in Dockerfile by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/328
* PV-350: Remove django-reversion by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/329
* Update Admin UI searches and PDF-export by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/331
* PV-350: Add temporary vehicle events (add, remove), add missing change address event by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/332
* Fix Admin UI permit ending and exporters by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/333
* Admin UI: Prevent secondary permit end date to exceed first active permit by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/335
* Update Talpa checkout orders to have two decimals by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/336
* Permit emails: Use permit end time only with fixed-period permit by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/334
* Order partial refunds support by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/337
* Fix: Permit editing admin by @amanpdyadav in https://github.com/City-of-Helsinki/parking-permits/pull/338
* Update GitHub CI Python and PostGIS versions by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/341
* PV-363: Add PASI CSV import command by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/340
* PV-519: Add end time for open-ended permits' order items, show current period end time for open-ended permit exports/emails. by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/345
* [Snyk] Security upgrade setuptools from 39.0.1 to 65.5.1 by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/311
* [Snyk] Security upgrade setuptools from 39.0.1 to 65.5.1 by @snyk-bot in https://github.com/City-of-Helsinki/parking-permits/pull/312
* [Snyk] Security upgrade wheel from 0.37.1 to 0.38.0 by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/292
* [Snyk] Security upgrade setuptools from 39.0.1 to 65.5.1 by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/342
* [Snyk] Fix for 2 vulnerabilities by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/343
* Fix: Round VAT percentage to an integer in Talpa integration by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/346
* PV-519: Fix typo in permit info email template by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/350
* Add support for Talpa Subscription events by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/358
* Subscription renewals by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/364
* Cancel linked Talpa order and subscription by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/365
* Add apartment support for addresses by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/366
* Make update_or_create_address null-safe by @danipran in https://github.com/City-of-Helsinki/parking-permits/pull/368
* Feature/pv 614 prevent duplicate address creation by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/372
* Fix open-ended permit deletion to work with latest Talpa-integration requests by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/373
* Permit-form DVV customer search should also take address apartments into account by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/374
* Use customer full name in customer notification emails by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/375
* Enhance Talpa subscription validation by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/376
* Fix subscription data format by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/377
* Add checkout_url to GraphQL schema by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/378
* Always check subscription existence by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/379
* Improve "right of purchase" Talpa webhook handling by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/380
* Use vehicle decommissioned status directly by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/381
* Adapt to changed Talpa resolve price schema by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/382
* Update Subscription renewal process to match latest Talpa-specifications by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/383
* Use only valid permits in order renewal phase by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/385
* Round refund prices to two-decimal precision without localization by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/386
* Improve temporary vehicle email templates by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/387
* Improve Talpa-views error handling by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/388
* Update customer info retrieval by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/392
* Always use permit start- and end-times in permit emails by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/393
* Use Base64-encoded PNG-image as Helsinki logo in emails by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/394
* Set emission to zero if None by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/395
* Handle multiple values and previous vehicles in order search by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/396
* Pv 624 order search fixes by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/399
* Pv 655 change address bugfix by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/400
* Set end_time when start_time is set by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/401
* Fix datetime-format to use milliseconds by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/402
* Set Helsinki time zone when creating Talpa order by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/403
* Update talpa checkout data labels by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/404
* Start time should always be parsed before end time calculation by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/405
* Ensure start_time is normalized to local timezone before doing by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/406
* Improve permit text search by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/408
* Fix open-ended permit order item dates by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/409
* Remove Traficom checks from PASI CSV-import by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/410
* Multiple refunds per order by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/411
* Add Talpa resolve product endpoint with tests by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/413
* Localize Talpa checkout data by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/412
* Talpa Order renewal fixes by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/414
* Always bypass Talpa order cancel event handling by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/415
* Call Talpa cancels as final step in permit ending by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/416
* Allow open-ended permit renewal for address and vehicle changes by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/418
* Automatic permit expiration cronjob updates by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/420
* Set default emission value from Traficom to 0 if none found. by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/421
* When checking if vehicle is low-emission, check 0 as well as None by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/424
* Do not create an order if the pricing is equal when updating permit by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/425
* Handle open ended permit price change month count by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/426
* Add base_price and discount_price to Product in GetPermits resolver by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/427
* Skip Refund creation when ending open-ended permit by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/428
* Show traficom restrictions by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/430
* Apply 2nd vehicle premium to unit price after setting from discount by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/431
* Add canBeRefunded to webshop GraphQL schema by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/432
* When fetching customer info from DVV, look up active permits from database by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/433
* Add totalRefundAmount to webshop permit GraphQL by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/434
* When calculating product prices, apply 2nd vehicle premium to base_price by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/435
* Update Helsinki profile GDPR implementation by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/436
* Add extra check if permit is refundable: if open ended and end time > 1 by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/437
* Traficom error message fixes by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/438
* Make Helsinki address checks optional by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/439
* Check if Swedish address is not null before parsing by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/440
* Open-ended permit refund amount should depend on total refund amount by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/441
* Remove Traficom attributions from PDF and CSV files. by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/443
* Secure cookie/session changes  by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/444
* Pv 758 vat calculation fixes by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/445
* Update VAT and net price calculations for individual orders. by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/447
* Pass iban to Subscription.cancel() by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/448
* Use calc_vat_price() for permit price list change by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/450
* When TRAFICOM_MOCK environment variable is set, fetches Traficom details from local db by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/451
* Use correct VAT amounts in refund emails by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/452
* Add message change to include data restrictions check. by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/454
* Add Traficom service unit tests by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/455
* Ensure that the permit prices resolver sets correct timezone for start by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/456
* Add the start time to customer active permits in admin GraphQL. by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/457
* Use localtime explicitly when checking permit statuses by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/458
* Ensure any single quotes in the address passed to WSF are escaped by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/459
* Traficom carbon fixes by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/460
* Ensure we compare the street name correctly when extracting geometric by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/461
* Fix talpa rounding error by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/462
* Update resolve-product endpoint to always send also modified order item metadata by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/464
* Update Vehicle classes and driving class mappings by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/466
* Log closed permit id on expiration of permits by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/469
* Bypass traficom setting by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/465
* Use only vehicle own weight as weight limit by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/470
* Mark permit as cancelled after 15 minutes of order creation by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/472
* Permit can be ended if current period end time same day or less than by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/473
* Improve mail error handling by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/474
* Add one month using localtime by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/475
* Cancel order and it's permits in ORDER_CANCELLED-event by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/476
* Update low emission discount email contents by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/477
* Send announcements only to valid permits by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/478
* Update Talpa order cancellation conditions by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/479
* Temporarily disable vehicle user check by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/480
* Add ParkingPermitExtensionRequest model and workflows by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/471
* Add PERMIT_EXTENSIONS_ENABLED flag to allow extending permits by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/481
* Update vehicle fetch logic by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/482
* Use more explicit JSON key-formats by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/484
* Second permit extension month limit by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/483
* Call Parkkihubi in ParkingPermit.extend_permit() method by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/485
* Validate order only when orderId and userId exists by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/486
* Cancel order and it's permits only when the permit was marked to be ended immediately  by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/487
* Added admin resolver for creating a permit extension. by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/488
* Add Parking permit event types for customer and admin extension by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/489
* Regard vehicle without emissions as normal vehicle by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/490
* Enforce upper case for all manually entered national ID numbers. by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/491
* Permit active temporary vehicle should be None if current time outside by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/492
* Update vehicle with the exact registration number returned from Traficom by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/493
* Set validity period of add/remove temp vehicle permits to the temp by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/494
* Normalize address fields returned from DVV by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/495
* Calculate Talpa pricing by subtracting VAT from gross to give net. by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/497
* Ensure that the end time accounts for DST by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/496
* Send permit expiration email only for fixed-period permits by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/498
* Allow start and end times for temp vehicles before current time.  by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/499
* Add command to find and adjust open ended permits with local time 0:59 by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/500
* Add modifications to Vehicle Admin: restrictions and users can be empty by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/501
* Add direct support for L3e-class vehicles by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/502
* Set end time of temp vehicle to permit end time if the latter is before by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/503
* Admin UI search fixes by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/504
* Cron to delete permits extensions by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/505
* Add talpa_update_card_url to Order model. by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/506
* Parkkihubi changes by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/507
* Set status_changed_at for extension requests in management command. by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/508
* Add resolver_utils module for common functionality between resolver and admin resolver by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/509
* Avoid re-fetching vehicle after initial lookup by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/510
* Update card link by @danjacob-anders in https://github.com/City-of-Helsinki/parking-permits/pull/511
* Add vehicle and permit for order in extended permit by @tonipel in https://github.com/City-of-Helsinki/parking-permits/pull/512
* Add support for more detailed L3-vehicle classes by @mhieta in https://github.com/City-of-Helsinki/parking-permits/pull/513
* Add talpa order id to api by @tonipel in https://github.com/City-of-Helsinki/parking-permits/pull/514
* Add new driving licences and classes by @tonipel in https://github.com/City-of-Helsinki/parking-permits/pull/515
* Fix bug in traficom vehicle api by @tonipel in https://github.com/City-of-Helsinki/parking-permits/pull/516
* Add fallback to L3eA1 for motorcycles in case traficom doesn't return power or vehicle sub class by @tonipel in https://github.com/City-of-Helsinki/parking-permits/pull/517
* Cleanup and refactor L3 -classification in traficom api by @tonipel in https://github.com/City-of-Helsinki/parking-permits/pull/518
* Change admin ui order date search to search orders by @tonipel in https://github.com/City-of-Helsinki/parking-permits/pull/519
* Fix date search by @tonipel in https://github.com/City-of-Helsinki/parking-permits/pull/520
* Add logging to payment view by @tonipel in https://github.com/City-of-Helsinki/parking-permits/pull/521
* Update packages by @tonipel in https://github.com/City-of-Helsinki/parking-permits/pull/522
* Update python and django versions by @tonipel in https://github.com/City-of-Helsinki/parking-permits/pull/523
* Add missing package by @tonipel in https://github.com/City-of-Helsinki/parking-permits/pull/525
* Add new test cases. Handle special chars and if no ssn is received. by @tonipel in https://github.com/City-of-Helsinki/parking-permits/pull/524

## New Contributors
* @sam-hosseini made their first contribution in https://github.com/City-of-Helsinki/parking-permits/pull/1
* @AnttiKoistinen431a made their first contribution in https://github.com/City-of-Helsinki/parking-permits/pull/11
* @mhieta made their first contribution in https://github.com/City-of-Helsinki/parking-permits/pull/14
* @amanpdyadav made their first contribution in https://github.com/City-of-Helsinki/parking-permits/pull/23
* @mingfeng made their first contribution in https://github.com/City-of-Helsinki/parking-permits/pull/55
* @SuviVappula made their first contribution in https://github.com/City-of-Helsinki/parking-permits/pull/153
* @dependabot made their first contribution in https://github.com/City-of-Helsinki/parking-permits/pull/167
* @danipran made their first contribution in https://github.com/City-of-Helsinki/parking-permits/pull/263
* @snyk-bot made their first contribution in https://github.com/City-of-Helsinki/parking-permits/pull/312
* @danjacob-anders made their first contribution in https://github.com/City-of-Helsinki/parking-permits/pull/372
* @tonipel made their first contribution in https://github.com/City-of-Helsinki/parking-permits/pull/512
* @Nukasev made their first contribution in https://github.com/City-of-Helsinki/parking-permits/pull/585

**Full Changelog**: https://github.com/City-of-Helsinki/parking-permits/commits/release-1.0.0
